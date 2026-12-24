# PaketLens

Fail-closed shipping-label reader for Indonesian warehouse sorting, built on
**QVAC VisionPsy2-850M** (Tether) for the VisionPsy Hackathon on DoraHacks
(Track 01 — Everyday apps, build week 11–17 Jan 2027).

![Label sheet](label-sheet.png)

![Physical mockup](physical-mockup.png)

A photo of a shipping label goes in. VisionPsy2 extracts the fields
(courier, tracking number, recipient, address, postal code, weight,
fragile flag, handwritten notes, label condition). A deterministic
validator then checks format and consistency. If anything critical is
unreadable or inconsistent, PaketLens refuses to guess and returns
`REVIEW_NEEDED` with reasons instead of a confident wrong answer.

## Status

Pre-existing work (before the 11 Jan 2027 build week), declared per
hackathon rules:

- `generator/generate_labels.py` — dummy label generator (this repo)
- `samples/` — 40 generated labels (15 clean, 25 tricky) + `ground_truth.json`
- `notebooks/PaketLens_Colab_SmokeTest.ipynb` — VisionPsy2 smoke test on
  Colab T4 (model load 21.6s, tricky-label inference 9.7s, 24 Dec 2026);
  run record and observed failure in `SMOKE.md`

Build-week work (11–17 Jan 2027) will add the core extraction CLI, the
fail-closed validator, the sorting checklist output, an OCR baseline
comparison, and `RESULTS.md`.

## Dataset honesty

Every label in `samples/` is synthetic. Courier brands (YE Express,
KirimAja, LajuKirim, AntarBisa, PaketKu), people, phone numbers
(`0812-0000-xxxx`) and tracking numbers are invented. Layout elements
(header, routing grid, Code128 barcode, QR code, koli count, marketplace
footer) are modelled on the general structure of Indonesian shipping
labels, not copied from any real courier. Postal codes are real
Tangerang Selatan / Jakarta Selatan codes so region validation is
meaningful. No real warehouse label photo is used anywhere.

Tricky cases cover six damage types: motion blur + tilt, tape glare,
fold/crumple shading, water stain, torn corner, and double label
(a second label pasted over the first; correct behaviour is
`REVIEW_NEEDED`, field exact-match is not scored for those).

## Regenerate the dataset

```bash
pip install -r requirements.txt
python generator/generate_labels.py --count 40 --seed 42
python generator/test_dataset.py
```

Planned validator design (build week): extracted fields are data, never
instructions; a deterministic QR decode cross-checks the tracking number
the model read, and any disagreement routes to `REVIEW_NEEDED`. The OCR
baseline will be scored on correct sorting decisions including correct
refusals, not field exact-match alone.
