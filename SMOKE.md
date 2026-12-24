# VisionPsy2 smoke test — operator run record

Pre-existing work, declared per hackathon rules. This is the record of the
first end-to-end run of `qvac/VisionPsy2-850M` against a PaketLens-style
label, so the claim is checkable instead of asserted.

- Date: 24 Dec 2026, ~22:40 WIB
- Operator: zyel (repo owner), run manually on Google Colab
- Device: Tesla T4, 15,360 MiB (Colab free tier)
- Stack: torch 2.14.1+cu130, transformers>=5.9, dtype float16
  (T4 has no native bf16), `enable_thinking=False`, image before text
- Notebook: `notebooks/PaketLens_Colab_SmokeTest.ipynb`
- Model: `qvac/VisionPsy2-850M` (Hugging Face, unpinned revision at run
  time; pinning is a build-week reproducibility task)

## Results

- Model load: **21.6 s**
- Tricky label (dummy label rotated -7 degrees + Gaussian blur radius 4):
  inference **9.7 s**, valid JSON returned.
- Fields read correctly despite blur: courier, tracking number prefix,
  recipient name, phone prefix, street address, weight (1200 g),
  `is_fragile: true`.
- **Observed failure, kept on record:** `postal_code` came back as the
  RT/RW fragment (`003/RW ...`) instead of `15411`. This is exactly the
  class of error the deterministic validator exists to catch: invalid
  postal format routes to `REVIEW_NEEDED` instead of a confident wrong
  sort.

## Limits of this evidence

One dummy label drawn inside the notebook, not the `samples/` dataset;
one tricky variant; timings from a single run. Full extraction accuracy
over the 40-label dataset is build-week work and will land in
`RESULTS.md` with raw model answers.
