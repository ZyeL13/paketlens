# Design reference

`design-reference.jpg` is an AI-generated concept board created by the
project owner on 25 Dec 2026 to choose the fictional courier lineup
(YE Express, YE Cargo, PaketKu, AntarBisa, KilatOne), their character,
and their colors.

It is a design reference only:

- It is **not** part of the dataset and has no ground truth.
- Small text in the image is AI gibberish; its barcodes and QR codes
  are **not valid** and must not be scanned or scored.
- Every label in `samples/` is rendered by `generator/generate_labels.py`
  from `generator/brands.json`, with code-generated Code128/QR that
  decode to the ground-truth tracking number.
