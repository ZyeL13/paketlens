# VisionPsy2 smoke test — operator run record

Pre-existing work, declared per hackathon rules. This is the record of the
first end-to-end runs of `qvac/VisionPsy2-850M` against a PaketLens-style
label, so the claim is checkable instead of asserted. The executed
notebook with full outputs is committed at
`notebooks/PaketLens_Colab_SmokeTest.ipynb`.

- Operator: zyel (repo owner), run manually on Google Colab
- Device: Tesla T4, 15,360 MiB (Colab free tier)
- Stack: torch 2.14.1+cu130, transformers>=5.9, dtype float16
  (T4 has no native bf16), image before text. Note: this transformers
  version warns `enable_thinking` is not a valid processor kwarg and
  ignores it; the chat template default is non-thinking per the model
  card, so behaviour matches the recommended setup.
- Model: `qvac/VisionPsy2-850M` (Hugging Face). Runs used the default
  revision; the repo `main` revision as of 25 Dec 2026 is
  `f394118eec4441c9a3f3e282402778f550ca8241` (last modified 10 Dec 2026,
  before both runs, so both runs used this revision). Build-week code
  will pin `revision=` to this SHA.

## Run 1 — 24 Dec 2026, ~22:40 WIB

- Model load: **21.6 s**; tricky label (rotated -7 degrees + Gaussian
  blur radius 4) inference: **9.7 s**, valid JSON.
- Read correctly despite blur: courier, tracking prefix, recipient,
  phone prefix, street, weight, `is_fragile: true`.
- Failure: `postal_code` returned the RT/RW fragment instead of `15411`.

## Run 2 — 25 Dec 2026, ~01:20 WIB (executed notebook committed)

Prompt schema after audit fix M4 (nullable `is_fragile`, `water` +
`unknown` conditions, `service`/`sender` fields).

- Model load: **31.7 s** (includes download variance).
- Clean label: inference **28.6 s**. Courier, service, tracking number,
  recipient, phone, full address and postal code `15411` all correct.
- Tricky label (blur + tilt): inference **17.5 s**. Same fields correct
  except the failures below.
- **Observed failures, kept on record:**
  1. `postal_code` on the tricky label again returned `003/RW 005`
     instead of `15411` — the same failure as run 1, reproducible.
     Invalid postal format routes to `REVIEW_NEEDED` in the validator.
  2. `weight_gram` returned `1.200` (the kilogram value) on both labels
     instead of `1200`. A plausibility range check catches this class.
  3. `sender` returned `null` on both labels although the label prints
     the sender. Null is the safe direction; recall is build-week
     prompt work.
  4. `label_condition` returned `clean` for the blurred/tilted label.
     Condition self-report is not trusted alone; the validator decides
     from field consistency and the QR cross-check.

## Limits of this evidence

One dummy label drawn inside the notebook, not the `samples/` dataset;
one tricky variant; timings from single runs and slower than run 1
(reference-kernel fallbacks for `causal_conv1d` /
`flash-linear-attention` are visible in the notebook warnings; the
llama.cpp GGUF path is the planned fast local route). Full extraction
accuracy over the 40-label dataset is build-week work and will land in
`RESULTS.md` with raw model answers.
