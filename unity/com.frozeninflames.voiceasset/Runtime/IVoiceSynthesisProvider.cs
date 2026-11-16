using System;
using System.Collections.Generic;

namespace FrozenInFlames.VoiceAsset
{
    /// <summary>A viseme event emitted during speech, for lip sync.</summary>
    public readonly struct VisemeEvent
    {
        public readonly string Viseme;
        public readonly float TimeSeconds;
        public readonly float DurationSeconds;

        public VisemeEvent(string viseme, float timeSeconds, float durationSeconds)
        {
            Viseme = viseme;
            TimeSeconds = timeSeconds;
            DurationSeconds = durationSeconds;
        }
    }

    /// <summary>The result of a synthesis request.</summary>
    public sealed class SynthesisResult
    {
        /// <summary>PCM samples, mono, at the voice's sample rate.</summary>
        public float[] Samples;
        public int SampleRate;
        /// <summary>Viseme timeline for the line, in spoken order.</summary>
        public IReadOnlyList<VisemeEvent> Visemes;
        /// <summary>
        /// True if the audio was produced by a reference implementation.
        /// Reference output is placeholder synthesis and is not the
        /// actor's voice (specification section 7).
        /// </summary>
        public bool IsReferenceOutput;
    }

    /// <summary>
    /// Synthesis back end for a voice. Implementations execute either a
    /// trained model (for example an ONNX runtime provider) or a reference
    /// parameter set. Providers are interchangeable behind this interface,
    /// and a provider must report honestly, through
    /// <see cref="SynthesisResult.IsReferenceOutput"/>, when its output is
    /// reference output.
    /// </summary>
    public interface IVoiceSynthesisProvider
    {
        /// <summary>Short provider name, shown wherever it is selected.</summary>
        string ProviderName { get; }

        /// <summary>True if this provider executes reference packages.</summary>
        bool IsReferenceProvider { get; }

        SynthesisResult Synthesize(
            VoiceAsset voice,
            IReadOnlyList<string> phonemes,
            IReadOnlyDictionary<string, float> deliveryParameters);
    }
}
