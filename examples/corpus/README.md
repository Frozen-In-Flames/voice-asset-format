# Published corpus: Aries Hilton

This directory is the published source corpus for the Aries Hilton voice
package, under the corpus directory convention of the Voice Asset Format
specification (SPEC.md, section 4.1.2). The corpus is published beside the
package so that the derivation of the model from this source, and from
nothing else, can be verified by anyone: hash every WAV file here and
compare the result with the `provenance.corpus.files` map in the package
manifest, or run:

```
python3 tools/voicepack.py validate \
    examples/aries-hilton-reference.voicepack --corpus examples/corpus
```

## Drop-in naming

The corpus is generated from `examples/recording-script.md`. Files are
named after the script's item identifiers, one WAV file per item:

- `A1.wav`: phonetic coverage paragraph
- `B1.wav`: phoneme coverage words
- `C1.wav` to `C10.wav`: connected speech sentences
- `D<line>-<delivery>.wav`: delivery set, lines D1 to D6, each in the six
  deliveries neutral, warm, firm, angry, whisper, excited (for example
  `D3-warm.wav`)
- `E1.wav`: numbers and letters
- `F1.wav` to `F12.wav`: game lines

When the corpus files are placed here, the package manifest's corpus
record is populated with their SHA-256 hashes and the package is rebuilt.
No restructuring is required: the manifest already declares this naming.
