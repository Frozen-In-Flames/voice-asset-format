# Voice Corpus Capture Kit: Record Your Clone Set in One iPhone Session

Everything in this kit comes from the **Voice Asset Format Specification,
version 1.0.0** (`SPEC.md` in the `voice-asset-format` repository) and its
reference corpus script, `examples/recording-script.md`, which the spec
names as the reference instance of the standard corpus (SPEC section 6.5).
No prompt, file name, or format rule here is invented. Where this kit gives
practical recording advice rather than a spec rule, it says so.

You record the whole set on your iPhone, in one session, with no computer
in the chain. The recordings stay on your phone until you choose to share
the folder. This kit collects nothing and uploads nothing.

## What you are recording

The standard corpus (SPEC section 6.5) is **61 clips**:

| Set | Clips | What it covers |
| --- | --- | --- |
| A | 1 | Phonetic coverage paragraph: the full phoneme inventory in connected prose |
| B | 1 | Phoneme coverage words: each phoneme in initial, medial, and final position |
| C | 10 | Connected speech sentences: coarticulation across word boundaries |
| D | 36 | Delivery set: 6 lines, each in 6 deliveries (neutral, warm, firm, angry, whisper, excited), grounding the delivery controls of SPEC section 6.2 |
| E | 1 | Numbers and letters, spoken in full |
| F | 12 | Game lines: short command and reaction lines, the package's domain lines |

The phoneme inventory is ARPAbet (SPEC section 6.1; the package's
`phonemes.json` declares `arpabet`). Set B is built so every ARPAbet
phoneme appears at the start, middle, and end of a word, which is the
coverage the format's phoneme-to-viseme mapping is exercised against.

The recording script estimates roughly ten minutes of total audio for the
full set.

## The rules (all from the spec)

1. **WAV format.** Corpus audio files are in WAV format (SPEC
   section 4.1.2).
2. **One file per item, named after the item.** The file name is the item
   identifier with the `.wav` extension: `A1.wav`, `B1.wav`, `C1.wav` to
   `C10.wav`, `E1.wav`, `F1.wav` to `F12.wav` (SPEC section 4.1.2).
3. **Delivery files carry the delivery in the name:**
   `D<line>-<delivery>.wav`, for example `D3-warm.wav`. Lines are D1 to
   D6; deliveries are `neutral`, `warm`, `firm`, `angry`, `whisper`,
   `excited`, spelled exactly like that, lowercase (SPEC sections 4.1.2
   and 6.5).
4. **Names match exactly.** The release verification of SPEC section
   4.1.2 compares the corpus folder against the package manifest file by
   file: every declared file present, and no undeclared audio file
   present. A capital letter in the wrong place (`D3-Warm.wav`) or an
   extra take (`F7-take2.wav`) is a mismatch, which is why the self-check
   below reports them instead of quietly accepting them.
5. **Clip length: the spec sets no rule.** SPEC 1.0.0 defines no minimum
   or maximum length for a corpus clip. Record each item as one natural
   take. The self-check prints each clip's duration as information only
   and never fails a clip for its length; it flags only a file with no
   audio in it at all.
6. **Where the files end up.** In a release, the corpus files sit in a
   directory named `corpus` beside the `.voicepack` file (SPEC
   section 4.1.2). You do not need to arrange that on the phone; it
   happens when the set is packaged.

## Session guidance (practical advice, not spec rules)

- Record somewhere quiet, with the phone about a hand's length from your
  mouth, and keep that distance for the whole session so every clip
  sounds like the same room.
- Turn on Do Not Disturb so a call or notification cannot land in the
  middle of a take.
- Record one clip per item and title each clip with its item identifier
  (`A1`, `D3-warm`, and so on) as you go. Titling as you record is what
  makes the final naming step take minutes instead of an hour.
- One format note: the iPhone's built-in Voice Memos saves in its own
  format, not WAV. If you record there, the self-check will list those
  clips as wrong format, plainly, and they can be converted when you
  share the folder, with no re-recording needed. A recorder app set to
  WAV avoids that step. Either way, do not re-record a good take just
  because of the file format.
- If a take goes wrong, delete it and redo it on the spot. Extra takes
  left in the folder are reported by the self-check as unexpected files.
- When you are done, rename any clip whose title is not exact: in the
  Files app, long-press the file, choose Rename, and give it the exact
  name from the list below, including the `.wav` ending once the file is
  a WAV.

## The prompt list, in recording order

### A1. Phonetic coverage paragraph (one take)

> When the sunlight strikes raindrops in the air, they act as a prism and
> form a rainbow. The rainbow is a division of white light into many
> beautiful colors. These take the shape of a long round arch, with its
> path high above, and its two ends apparently beyond the horizon. There
> is, according to legend, a boiling pot of gold at one end. People look,
> but no one ever finds it. When a man looks for something beyond his
> reach, his friends say he is looking for the pot of gold at the end of
> the rainbow.

### B1. Phoneme coverage words (one take, pause briefly between words)

pat, bat, tap, dab, cat, gack, fat, vat, sat, zat, shot, azure, chat, jab,
hat, mat, gnat, lat, rat, wat, yacht, pill, bill, till, dill, kill, gill,
fill, villa, sill, zill, shill, chill, jill, hill, mill, nil, lily, rill,
pool, bull, tool, dual, cool, ghoul, fool, wool, soul, zoo, shoo,
chill-wind, juice, hoot, mule, yell, well, bed, dead, head, said, again,
friend, guess, any, many, aisle, eye, ice, Irish, oyster, boy, join, out,
house, cow, now, go, no, show, boat, note, book, cook, full, put, bird,
hurt, work, first, about, sofa, china, pencil, lemon, button, mountain,
kitten, happen, eaten.

### C1 to C10. Connected speech sentences (one take each)

- C1. The birch canoe slid on the smooth planks.
- C2. Glue the sheet to the dark blue background.
- C3. It is easy to tell the depth of a well.
- C4. These days a chicken leg is a rare dish.
- C5. Rice is often served in round bowls.
- C6. The juice of lemons makes fine punch.
- C7. The box was thrown beside the parked truck.
- C8. The hogs were fed chopped corn and garbage.
- C9. Four hours of steady work faced us.
- C10. A large size in stockings is hard to sell.

### D1 to D6. Delivery set (each line in all six deliveries)

Record each line six times, once per delivery, in this order: neutral,
warm, firm, angry, whisper, excited. That is 36 clips:
`D1-neutral.wav`, `D1-warm.wav`, `D1-firm.wav`, `D1-angry.wav`,
`D1-whisper.wav`, `D1-excited.wav`, and the same six for D2 through D6.

- D1. You came a long way to find me.
- D2. The gate is open. Move now.
- D3. I have seen this fire before.
- D4. Take what you need and go.
- D5. Nobody crosses this line.
- D6. We are not done yet.

### E1. Numbers and letters (one take)

Zero, one, two, three, four, five, six, seven, eight, nine, ten, eleven,
twelve, twenty, thirty, forty, fifty, sixty, seventy, eighty, ninety, one
hundred, one thousand, one million. A, B, C, D, E, F, G, H, I, J, K, L, M,
N, O, P, Q, R, S, T, U, V, W, X, Y, Z.

### F1 to F12. Game lines (one take each, neutral delivery)

- F1. Enemy spotted.
- F2. Quest complete.
- F3. I cannot carry any more.
- F4. The shop is open, if you have the coin.
- F5. Follow me.
- F6. Fall back.
- F7. That door has not opened in a hundred years.
- F8. You fight well. Who taught you?
- F9. The storm is getting worse.
- F10. Choose carefully. There is no going back.
- F11. Victory.
- F12. I will remember this.

## The self-check

The companion script `voice-corpus-self-check.py` checks a folder of your
recorded clips against the rules above. Run it against the folder when
you share the set from your phone:

```
python3 voice-corpus-self-check.py <folder-of-clips>
```

It reports, in plain language:

- **Missing** items, named by file and by what the item is, so you know
  exactly what to re-record.
- **Wrongly named** files, with the exact name each one should carry.
- **Wrong format** files (anything that is not WAV), per SPEC
  section 4.1.2.
- **Unreadable or empty** clips.
- **Unexpected audio files** that are not part of the standard corpus.

It fixes nothing, renames nothing, and drops nothing; it only reports.
Its verdict is `RESULT: COMPLETE` only when all 61 clips are present,
correctly named, and readable WAV files.

The check was proven on synthetic sample sets before this kit was
delivered: a complete conforming set of 61 clips passed, and a set with
one clip deleted (F7), one misnamed (`D3-Warm.wav`), and one in the wrong
format (`A1.m4a`) was flagged on all three counts, by name.

## Source

Voice Asset Format Specification, version 1.0.0: `SPEC.md` in the
`voice-asset-format` repository (workspace copy:
`~/workspace/voice-asset-format/SPEC.md`). Standard corpus: SPEC
section 6.5; reference instance: `examples/recording-script.md` in the
same repository; corpus naming convention: SPEC section 4.1.2 and
`examples/corpus/README.md`. Phoneme inventory: ARPAbet, SPEC section 6.1
and `examples/aries-hilton-reference/phonemes.json`.

## Next step: from recordings to a trained model

Recording is the first stage of the build. The fine-tuning guide in the
aries-voice-tts repository teaches the rest of the path: segmentation,
packaging as a voicepack, fine-tuning, checkpoint selection, and loading
the finished model. Read it here:
https://github.com/Frozen-In-Flames/aries-voice-tts/blob/main/FINE-TUNING.md
