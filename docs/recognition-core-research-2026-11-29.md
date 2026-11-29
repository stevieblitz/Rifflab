# RiffLab recognition-core research — 29 November 2026

**Status:** research only. No recognition code or published releases changed. Source backup: `backup/rifflab-181-before-core-research-2026-11-29`, exact build-181 commit `2e79bf351110a2d5bee0b15185caba5883fc7ca1`.

## Problem and desired outcome

The current note grid has too many fleeting wrong labels and inconsistent sustained notes (example: Static God at 00:32). The desired primary experience is a **stable playable chord/root accompaniment** similar in purpose to Chordify, not a literal transcription of every transient. Exact 1:1 note transcription of arbitrary, distorted polyphonic music is not a realistic guaranteed goal.

Chordify's own description says its pipeline combines deep neural **chord recognition** and **beat tracking**, with chord placement on the beats, rather than treating every instantaneous peak as a new musical event:
https://support.chordify.net/hc/en-us/articles/360002221018-What-is-Chordify

## Findings about existing RiffLab (based on source)

* `ai_worker.py`: `chords()` uses a comparatively basic CQT/STFT-style chroma/template and temporal decoder. `chords_instruments()` depends on separate stems; `bass_notes_full_mix()` estimates lower-frequency roots but **is not chord recognition**.
* `app.py`: `rebuild_chords()` feeds the timeline through `accompaniment.simplify_for_accompaniment()` to group notes at beat intervals. This can reduce clutter but cannot repair a wrong chord/root emitted by the detector.
* On newly downloaded music, the route can play without stems, but the full-mix notes and the optional stem-derived notes are distinct inference problems. Disentangle these tracks in UI and cache.
* Source/main and the Build 181 branch are not being modified by this research.
* Existing `chord_comparison.py` and tests can normalize/score chord changes; expand this evaluation rather than eyeballing screenshots.

## Candidates to benchmark

| Candidate | Strengths | Weaknesses / integration | Verdict |
|---|---|---|---|
| **LV-Chordia** (OpenMIRLab, ISMIR 2019 model) | Pretrained 5-network ensemble, temporal HMM, JSON/CLI, modern PyTorch, MIT; ~28 MB weights bundled and offline | CPU compute and memory; evaluate on distorted rock. Current install from GitHub, not new PyPI releases | **First model baseline** |
| **Chordotomy (model engine)** | Integrates LV-Chordia with beat-aware decoding/Beat This!; reference benchmark and editable timeline | More dependencies, model/beat weights and slower CPU path; small community project; own benchmarks not directly RiffLab performance | **First complete-pipeline candidate** |
| **ChordMini BTC / BTC** | Trained neural chord classification and smoothing; MIT code; modern research | Checkpoint redistribution conditions and secure model loading must be checked independently; benchmark locally | **Alternative to compare** |
| **Chordino / NNLS Chroma** | Long-standing conventional harmony baseline; useful for checking whether neural model beats a simple classic | GPL and Windows Vamp plugin/64-bit packaging overhead | **Baseline only, not default bundled without license review** |
| **Beat This!** | Neural beat/downbeat model (MIT code and weights); provides stable musical positioning | Beats are NOT chords; extra inference, weight size, and on first-run weights may download | **Beat backbone when it improves aligned accuracy** |
| **Spotify Basic Pitch** | Polyphonic note-to-MIDI transcription for relatively isolated instruments | Not primarily chord labeling for complete rock mixes, can emit many transient notes | **Optional detailed transcription only, not Chordify-like default** |

Sources:
* https://github.com/openmirlab/lv-chordia
* https://github.com/zeikar/chordotomy and https://github.com/zeikar/chordotomy/blob/main/docs/evaluation.md
* https://github.com/ptnghia-j/ChordMini
* https://github.com/CPJKU/beat_this
* https://github.com/ohollo/chord-extractor
* https://github.com/spotify/basic-pitch

**Evidence caution:** Chordotomy's October 2026 evaluation reports LV-Chordia, BTC, ChordMini, and its own beat-snapped engine on Tiny AAM/GuitarSet, with own methodological disclosures. It is an encouraging third-party benchmark, not an independent verification on RiffLab, Static God, or real Osees recordings. In its published table the model engine improves its own DSP baseline materially, but the datasets are small or solo-guitar and Beat This! has training-overlap caveats. Never claim equality to Chordify based on this.

## Recommended architecture (behind a feature flag on NEW research branch)

1. **Open and play immediately**; source audio is canonical. No compulsory Demucs for initial chords.
2. Separate backends by task: `chord_engine` (harmony root + quality), `beat_engine` (beats/downbeats), `note_engine` (bass/guitar notes, only when requested).
3. Prototype LV-Chordia vs Chordotomy model engine vs current RiffLab on same audio, with same chord vocabulary and reference. ChordMini and Chordino secondary controls.
4. Convert model probabilities to a **beat-synchronous chord sequence** with hysteresis / duration-aware segmentation and optional explicit no-chord. Avoid blind fixed two-beat windows: allow genuine half-bar/beat changes.
5. Play-Along default: **root/major/minor** with concise stable blocks and confidence handling. Separate Detailed transcription and preserve raw events for comparison.
6. Cache model output with `audio hash + engine/version + model checksum + settings`; keep per-song identity independent from metadata/editable title. Never silently reuse old analysis cache under a new model.
7. Analyze long concert audio in overlapping bounded chunks, reconcile segment edges, support cancel and resume; measure peak RAM and CPU.
8. Preserve saved manual corrections and let user mark uncertain chord blocks. Do not let fresh model output overwrite user edits.

## Acceptance protocol / stop criteria

Use *the same audio* across engines, with consent/local source files; no copyrighted tracks committed to the repo. Ask the user for a lawful local audio extract from Static God if no local file is available to the benchmark agent.

* Benchmark at least ten diverse real full-mix tracks incl. Static God, distorted guitar, bass-driven music, silence/intro, live concert and alternate tunings.
* Ground truth reviewed by ear or supplied chord charts and annotated timestamps. Chordify may be used as a **visual comparison**, but not assumed infallible or silently scraped.
* Measures: duration-weighted **root** and **major/minor** agreement; beat alignment error; false changes/minute; omission rate; onset delays; no-chord handling; wall-clock import-to-play and import-to-first-chord; peak memory; repeatability; Windows packaged startup.
* A candidate only replaces the default if it **clearly and repeatedly** outperforms Build 181 with practical load times, safe licensing, and stable Windows tests. Until then, keep Build 181 and the backup unchanged.

## License and deployment warnings

* LV-Chordia source/checkpoints are listed as MIT; retain copyright notices and pin/checksum assets before packaging. Their README says new versions should be installed from git; historical PyPI releases remain historical.
* Beat This! code and published weights are MIT; first-run model download can undermine immediate offline availability unless explicitly packaged with notices.
* For BTC/ChordMini, verify separate model-checkpoint provenance, license and safe loading. MIT *code* does not automatically settle licensing of every third-party checkpoint.
* Chordino GPL/Vamp dependencies would change redistribution requirements and complicate Windows shipping.
* Isophonics annotations and some training datasets have restrictions, distinct from the model code licenses. Do not bundle copyrighted music with tests.

## Next engineering step

A **standalone benchmark harness**, without Qt or writing into production song/library files. Feed the same WAV to engines and emit JSON + timed chord comparison + runtime/RAM report. Implement on a further isolated research branch; only consider integrating the winning engine after actual results.
