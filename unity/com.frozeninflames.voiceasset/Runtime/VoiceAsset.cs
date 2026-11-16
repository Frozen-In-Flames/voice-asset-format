using System.Collections.Generic;
using UnityEngine;

namespace FrozenInFlames.VoiceAsset
{
    /// <summary>
    /// A voice imported from a .voicepack package (Voice Asset Format,
    /// specification version 1.0.0). The asset carries the identity,
    /// credit, license, provenance summary, model status, and the phoneme
    /// to viseme mapping of the package it was imported from. The model
    /// status is part of the asset and must be surfaced wherever the voice
    /// is presented: a status of Reference means the package holds a
    /// reference implementation, not a trained model of the actor's voice.
    /// </summary>
    [CreateAssetMenu(fileName = "VoiceAsset", menuName = "Voice Asset/Voice Asset")]
    public sealed class VoiceAsset : ScriptableObject
    {
        public enum ModelStatus
        {
            Trained,
            Reference
        }

        [Header("Identity")]
        public string VoiceId;
        public string VoiceName;
        public string Actor;
        public string License;
        public string FormatVersion;

        [Header("Model")]
        public ModelStatus Status;
        public string ModelRuntime;
        public int SampleRate;

        [Header("Provenance")]
        [TextArea] public string SourceRecordings;
        [Tooltip("recorded, clone-generated, or none (specification 4.1.1).")]
        public string CorpusSource;
        [Tooltip("Provenance metadata: the platform hosting the voice " +
                 "clone, when CorpusSource is clone-generated.")]
        public string ClonePlatform;
        [TextArea] public string CreationTool;
        [TextArea] public string Consent;

        [Header("Lip synchronization")]
        [Tooltip("Phoneme to viseme mapping, stored as parallel arrays.")]
        public string[] Phonemes;
        public string[] Visemes;

        [Header("Delivery")]
        public string[] EmotionNames;

        [Header("Pronunciations")]
        public string[] PronunciationWords;
        public string[] PronunciationSequences; // space separated phonemes

        private Dictionary<string, string> _visemeByPhoneme;
        private Dictionary<string, string[]> _pronunciations;

        /// <summary>Returns the viseme for a phoneme, or "sil".</summary>
        public string VisemeFor(string phoneme)
        {
            if (_visemeByPhoneme == null)
            {
                _visemeByPhoneme = new Dictionary<string, string>();
                if (Phonemes != null && Visemes != null)
                {
                    int count = Mathf.Min(Phonemes.Length, Visemes.Length);
                    for (int i = 0; i < count; i++)
                        _visemeByPhoneme[Phonemes[i]] = Visemes[i];
                }
            }
            return _visemeByPhoneme.TryGetValue(phoneme, out string viseme)
                ? viseme
                : "sil";
        }

        /// <summary>
        /// Returns the package supplied phoneme sequence for a word, or
        /// null if the word has no override in pronunciations.json.
        /// </summary>
        public string[] PronunciationFor(string word)
        {
            if (_pronunciations == null)
            {
                _pronunciations = new Dictionary<string, string[]>();
                if (PronunciationWords != null && PronunciationSequences != null)
                {
                    int count = Mathf.Min(PronunciationWords.Length,
                                          PronunciationSequences.Length);
                    for (int i = 0; i < count; i++)
                        _pronunciations[PronunciationWords[i]] =
                            PronunciationSequences[i].Split(' ');
                }
            }
            return _pronunciations.TryGetValue(word.ToLowerInvariant(),
                                               out string[] sequence)
                ? sequence
                : null;
        }

        /// <summary>True if this voice is a trained model of the actor.</summary>
        public bool IsTrainedVoice => Status == ModelStatus.Trained;
    }
}
