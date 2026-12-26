# Real-photo pilot protocol

Status: planned, photos not yet captured (25 Dec 2026).

Five printed labels (one per fictional brand, `print-set.pdf` prepared
by the generator; ground truth held by the operator) will be printed on
ordinary HVS paper, attached to cardboard, and photographed with an
itel S23. This is a **pilot real-world validation**, not proof of
generalization:

- n=5 cannot support a robustness or accuracy-improvement claim.
- HVS paper is not thermal paper: this validates detection of printed
  labels under photographic conditions, not thermal-printer
  characteristics (fading, heat streaks, low contrast).
- The itel S23 is a real low-end device, which is good device
  variation, but five photos from one device are not a quality basis.

## Controlled variation

Each capture records its conditions so failures can be analysed:

| # | Label | Lighting | Angle | Distance | Fold/damage | Glare |
|---|-------|----------|-------|----------|-------------|-------|
| 1 | YE Express | bright, even | straight | ~30 cm | none | none |
| 2 | YE Cargo | indoor ambient | tilted ~20 deg | ~30 cm | none | none |
| 3 | PaketKu | indoor ambient | straight | ~30 cm | none | lamp reflection |
| 4 | AntarBisa | indoor ambient | straight | ~60 cm | none | none |
| 5 | KilatOne | indoor ambient | straight | ~30 cm | corner folded | none |

Actual conditions are recorded at capture time in
`real-photos/capture-metadata.json` (template below); deviations from
this plan are written down, not silently absorbed.

## Rules

1. The five photos are **held out**: no prompt tuning, threshold
   tuning, or validator tuning against them before the held-out
   evaluation is complete and reported.
2. Ground truth, SHA-256 of each photo file, and capture metadata
   (device, lighting, angle, distance, fold, glare) are stored with
   the photos.
3. Synthetic-dataset results and real-photo results are reported
   **separately** in RESULTS.md, never pooled into one number.
4. Report per-field precision/recall and every failure case for the
   pilot, with the small-n caveat stated next to the numbers.
5. No accuracy or robustness claim is made from five samples. The
   target is reproducibility: an auditor re-running the evaluation
   from the committed photos, hashes, metadata, and ground truth
   gets the same numbers.

## Capture metadata template

```json
{
  "device": "itel S23",
  "paper": "HVS A4, inkjet/laser (record actual)",
  "captured_at_wib": null,
  "photos": [
    {
      "file": "real_01_ye_express.jpg",
      "sha256": null,
      "brand": "YE EXPRESS",
      "lighting": null,
      "angle_deg": null,
      "distance_cm": null,
      "fold_or_damage": null,
      "glare": null
    }
  ]
}
```

## Does a real photo prove the model "sees"?

No. A correct extraction from a real photo proves the pipeline works
on a physical capture; it does not prove perception, because a model
can answer from priors (common postal codes, expected formats) without
reading the specific label. Evidence of seeing comes from controlled
interventions where the correct answer changes with the image:

1. **A/B pairs** — same label, one field changed (postal code,
   fragile stamp present/absent, handwritten note text). The output
   must change in exactly that field and nowhere else.
2. **Occlusion** — cover the postal code or tracking digits. Correct
   behaviour is null + REVIEW_NEEDED, never a confident guess.
3. **QR mismatch** — printed tracking number and QR encode different
   numbers. The validator must refuse; the model must not silently
   pick one.
4. **Handwriting** — a handwritten "PECAH BELAH" with no fragile icon
   must flip `is_fragile` to true with a manual-check flag.

The synthetic dataset already contains the raw material for 2-4
(double_label, torn, glare over digits, handwritten notes); build-week
evaluation reports these as named seeing-tests with expected vs actual,
separately from aggregate accuracy. The five real photos stay a pilot
of physical capture, and are not used as perception proof.
