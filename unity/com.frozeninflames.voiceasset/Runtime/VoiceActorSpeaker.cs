using System;
using System.Collections.Generic;
using System.Text.RegularExpressions;
using UnityEngine;

namespace FrozenInFlames.VoiceAsset
{
    /// <summary>
    /// A character's voice. Attach to a character, assign a VoiceAsset,
    /// and call Speak. Pronunciations are resolved from the package first,
    /// synthesis is delegated to the configured provider, and viseme
    /// events are raised on the VisemeTimeline event for the character's
    /// facial rig to consume.
    ///
    /// The default text analysis in this skeleton is deliberately minimal:
    /// it resolves package pronunciations and treats unknown words as a
    /// neutral vowel sequence. A production implementation substitutes a
    /// full grapheme to phoneme stage behind ResolvePhonemes.
    /// </summary>
    [RequireComponent(typeof(AudioSource))]
    public sealed class VoiceActorSpeaker : MonoBehaviour
    {
        [Tooltip("The voice this character speaks with.")]
        public VoiceAsset Voice;

        [Tooltip("Synthesis provider. Defaults to the reference provider, " +
                 "whose output is placeholder synthesis, not the actor's " +
                 "voice.")]
        public bool UseReferenceProvider = true;

        /// <summary>Raised with the viseme timeline when a line starts.</summary>
        public event Action<IReadOnlyList<VisemeEvent>> VisemeTimeline;

        /// <summary>Raised when a line finishes playing.</summary>
        public event Action LineFinished;

        private AudioSource _audioSource;
        private IVoiceSynthesisProvider _provider;

        public IVoiceSynthesisProvider Provider =>
            _provider ??= UseReferenceProvider
                ? (IVoiceSynthesisProvider)new ReferenceSynthesisProvider()
                : new ReferenceSynthesisProvider();

        private void Awake()
        {
            _audioSource = GetComponent<AudioSource>();
        }

        /// <summary>Speak a line with the neutral delivery.</summary>
        public void Speak(string line)
        {
            Speak(line, "neutral", null);
        }

        /// <summary>
        /// Speak a line. The emotion selects a delivery preset from the
        /// package; overrides adjust individual delivery parameters for
        /// this line only.
        /// </summary>
        public void Speak(string line, string emotion,
                          IReadOnlyDictionary<string, float> overrides)
        {
            if (Voice == null || string.IsNullOrWhiteSpace(line))
                return;

            if (Voice.Status == VoiceAsset.ModelStatus.Reference)
            {
                Debug.Log(
                    $"[VoiceAsset] '{Voice.VoiceName}' is a reference " +
                    "package. Output is placeholder synthesis, not the " +
                    "actor's voice.", this);
            }

            List<string> phonemes = ResolvePhonemes(line);
            var parameters = new Dictionary<string, float>
            {
                ["rate"] = 1.0f,
                ["pitch_shift"] = 0.0f,
                ["intensity"] = 0.5f
            };
            if (overrides != null)
            {
                foreach (var pair in overrides)
                    parameters[pair.Key] = pair.Value;
            }

            SynthesisResult result =
                Provider.Synthesize(Voice, phonemes, parameters);

            VisemeTimeline?.Invoke(result.Visemes);

            if (result.Samples != null && result.Samples.Length > 0)
            {
                AudioClip clip = AudioClip.Create(
                    "voice-line", result.Samples.Length, 1,
                    result.SampleRate, false);
                clip.SetData(result.Samples, 0);
                _audioSource.clip = clip;
                _audioSource.Play();
            }

            LineFinished?.Invoke();
        }

        /// <summary>
        /// Resolve a line to a phoneme sequence. Package pronunciations
        /// take precedence, per specification section 6.3.
        /// </summary>
        public List<string> ResolvePhonemes(string line)
        {
            var phonemes = new List<string>();
            foreach (Match word in Regex.Matches(line.ToLowerInvariant(),
                                                 "[a-z']+"))
            {
                string[] sequence = Voice.PronunciationFor(word.Value);
                if (sequence != null)
                {
                    phonemes.AddRange(sequence);
                }
                else
                {
                    // Minimal fallback: a neutral vowel per syllable
                    // estimate. Replaced by a grapheme to phoneme stage
                    // in production implementations.
                    phonemes.Add("AH");
                }
                phonemes.Add("SIL");
            }
            return phonemes;
        }
    }
}
