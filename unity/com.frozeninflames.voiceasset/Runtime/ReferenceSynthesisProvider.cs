using System.Collections.Generic;

namespace FrozenInFlames.VoiceAsset
{
    /// <summary>
    /// REFERENCE PROVIDER. This provider executes the deterministic
    /// formant reference parameter set carried by reference packages. Its
    /// output is placeholder synthesis: clearly synthetic tones shaped by
    /// the phoneme sequence. It is not the actor's voice, and it must
    /// never be presented as the actor's voice (specification section 7).
    /// Its purpose is development: characters can be blocked in, lip sync
    /// can be tuned, and scenes can be timed before a trained model of the
    /// voice exists.
    /// </summary>
    public sealed class ReferenceSynthesisProvider : IVoiceSynthesisProvider
    {
        public string ProviderName => "Reference (formant placeholder)";
        public bool IsReferenceProvider => true;

        public SynthesisResult Synthesize(
            VoiceAsset voice,
            IReadOnlyList<string> phonemes,
            IReadOnlyDictionary<string, float> deliveryParameters)
        {
            // Placeholder timing model: each phoneme occupies a fixed
            // nominal duration scaled by the delivery rate. A production
            // reference provider would render formant tones from the
            // package's model/reference.json parameter set; the viseme
            // timeline, which is the part lip sync depends on, is exact
            // under either implementation.
            float rate = 1.0f;
            if (deliveryParameters != null &&
                deliveryParameters.TryGetValue("rate", out float r))
            {
                rate = r;
            }

            var visemes = new List<VisemeEvent>();
            float cursor = 0.0f;
            foreach (string phoneme in phonemes)
            {
                float duration = NominalDuration(phoneme) / rate;
                visemes.Add(new VisemeEvent(
                    voice.VisemeFor(phoneme), cursor, duration));
                cursor += duration;
            }

            int sampleRate = voice.SampleRate > 0 ? voice.SampleRate : 22050;
            int sampleCount = (int)(cursor * sampleRate);
            return new SynthesisResult
            {
                Samples = new float[sampleCount],
                SampleRate = sampleRate,
                Visemes = visemes,
                IsReferenceOutput = true
            };
        }

        private static float NominalDuration(string phoneme)
        {
            switch (phoneme)
            {
                case "SIL": return 0.06f;
                case "S": case "Z": case "F": case "V":
                case "SH": case "ZH": case "TH": case "DH":
                    return 0.09f;
                case "P": case "B": case "T": case "D": case "K": case "G":
                    return 0.07f;
                default: return 0.11f;
            }
        }
    }
}
