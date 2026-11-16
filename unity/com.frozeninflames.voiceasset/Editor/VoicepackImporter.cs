using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using UnityEditor.AssetImporters;
using UnityEngine;

namespace FrozenInFlames.VoiceAsset.Editor
{
    /// <summary>
    /// Imports .voicepack packages (Voice Asset Format, specification
    /// version 1.0.0) as VoiceAsset ScriptableObjects. The importer reads
    /// the archive, requires the honesty declaration (model.status) to be
    /// present and valid, and carries the identity, credit, license,
    /// provenance, status, and phoneme to viseme mapping of the package
    /// into the asset. It does not strip or alter the model status, per
    /// specification section 7.
    ///
    /// Hash verification of every entry (specification section 4.3) is
    /// performed by tools/voicepack.py in this repository; a production
    /// importer performs the same verification in the editor before
    /// accepting a package.
    /// </summary>
    [ScriptedImporter(1, "voicepack")]
    public sealed class VoicepackImporter : ScriptedImporter
    {
        [Serializable]
        private sealed class ManifestDto
        {
            public string format;
            public string format_version;
            public string voice_id;
            public string voice_name;
            public string actor;
            public string license;
            public ProvenanceDto provenance;
            public ModelDto model;
        }

        [Serializable]
        private sealed class ProvenanceDto
        {
            public string source_recordings;
            public string corpus_source;
            public string clone_platform;
            public string creation_tool;
            public string consent;
        }

        [Serializable]
        private sealed class ModelDto
        {
            public string status;
            public string file;
            public string runtime;
            public int sample_rate;
        }

        public override void OnImportAsset(AssetImportContext ctx)
        {
            var entries = new Dictionary<string, string>();
            using (var archive = ZipFile.OpenRead(ctx.assetPath))
            {
                foreach (ZipArchiveEntry entry in archive.Entries)
                {
                    if (entry.Name.EndsWith(".json", StringComparison.Ordinal))
                    {
                        using var reader = new StreamReader(entry.Open());
                        entries[entry.FullName] = reader.ReadToEnd();
                    }
                }
            }

            if (!entries.TryGetValue("manifest.json", out string manifestJson))
                throw new InvalidDataException(
                    "voicepack: manifest.json is missing");

            ManifestDto manifest = JsonUtility.FromJson<ManifestDto>(manifestJson);
            if (manifest == null || manifest.format != "voicepack")
                throw new InvalidDataException(
                    "voicepack: manifest.format must be 'voicepack'");
            if (manifest.model == null ||
                (manifest.model.status != "trained" &&
                 manifest.model.status != "reference"))
            {
                throw new InvalidDataException(
                    "voicepack: model.status must be 'trained' or " +
                    "'reference' (honesty rule, specification section 7)");
            }

            var asset = ScriptableObject.CreateInstance<VoiceAsset>();
            asset.VoiceId = manifest.voice_id;
            asset.VoiceName = manifest.voice_name;
            asset.Actor = manifest.actor;
            asset.License = manifest.license;
            asset.FormatVersion = manifest.format_version;
            asset.Status = manifest.model.status == "trained"
                ? VoiceAsset.ModelStatus.Trained
                : VoiceAsset.ModelStatus.Reference;
            asset.ModelRuntime = manifest.model.runtime;
            asset.SampleRate = manifest.model.sample_rate;
            if (manifest.provenance != null)
            {
                asset.SourceRecordings = manifest.provenance.source_recordings;
                asset.CorpusSource = manifest.provenance.corpus_source;
                asset.ClonePlatform = manifest.provenance.clone_platform;
                asset.CreationTool = manifest.provenance.creation_tool;
                asset.Consent = manifest.provenance.consent;
            }

            if (entries.TryGetValue("phonemes.json", out string phonemesJson))
            {
                ParsePhonemeMapping(phonemesJson, asset);
            }

            if (entries.TryGetValue("pronunciations.json", out string pronJson))
            {
                ParsePronunciations(pronJson, asset);
            }

            if (entries.TryGetValue("delivery.json", out string deliveryJson))
            {
                asset.EmotionNames = ExtractObjectKeys(deliveryJson, "emotions");
            }

            ctx.AddObjectToAsset("voice", asset);
            ctx.SetMainObject(asset);
        }

        // The phoneme mapping is a flat string to string object. This
        // minimal extractor reads it directly, because JsonUtility does
        // not deserialize dictionaries. A production importer substitutes
        // a full JSON parser at this point.
        private static void ParsePhonemeMapping(string json, VoiceAsset asset)
        {
            var phonemes = new List<string>();
            var visemes = new List<string>();
            int start = json.IndexOf("\"mapping\"", StringComparison.Ordinal);
            if (start < 0) return;
            int open = json.IndexOf('{', start);
            int close = json.IndexOf('}', open);
            string body = json.Substring(open + 1, close - open - 1);
            foreach (string pair in body.Split(','))
            {
                string[] parts = pair.Split(':');
                if (parts.Length != 2) continue;
                phonemes.Add(parts[0].Trim().Trim('"'));
                visemes.Add(parts[1].Trim().Trim('"'));
            }
            asset.Phonemes = phonemes.ToArray();
            asset.Visemes = visemes.ToArray();
        }

        private static void ParsePronunciations(string json, VoiceAsset asset)
        {
            var words = new List<string>();
            var sequences = new List<string>();
            string trimmed = json.Trim().Trim('{', '}');
            foreach (string pair in trimmed.Split(new[] { "]," },
                                                  StringSplitOptions.None))
            {
                int colon = pair.IndexOf(':');
                if (colon < 0) continue;
                string word = pair.Substring(0, colon).Trim().Trim('"');
                string seq = pair.Substring(colon + 1)
                                 .Trim().Trim('[', ']')
                                 .Replace("\"", "").Replace(",", " ");
                words.Add(word);
                sequences.Add(seq.Trim());
            }
            asset.PronunciationWords = words.ToArray();
            asset.PronunciationSequences = sequences.ToArray();
        }

        private static string[] ExtractObjectKeys(string json, string field)
        {
            var keys = new List<string>();
            int start = json.IndexOf($"\"{field}\"", StringComparison.Ordinal);
            if (start < 0) return keys.ToArray();
            int open = json.IndexOf('{', start);
            int depth = 0;
            for (int i = open; i < json.Length; i++)
            {
                if (json[i] == '{') depth++;
                if (json[i] == '}' && --depth == 0) break;
                if (json[i] == '"' && depth == 1)
                {
                    int end = json.IndexOf('"', i + 1);
                    string candidate = json.Substring(i + 1, end - i - 1);
                    int after = end + 1;
                    while (after < json.Length &&
                           char.IsWhiteSpace(json[after])) after++;
                    if (after < json.Length && json[after] == ':')
                        keys.Add(candidate);
                    i = end;
                }
            }
            return keys.ToArray();
        }
    }
}
