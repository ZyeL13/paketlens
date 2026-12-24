#!/usr/bin/env python3
"""Ground-truth consistency checks for the PaketLens dummy dataset.

Run: python generator/test_dataset.py [samples_dir]
Exits non-zero on any failure. No pytest needed.
"""
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from generate_labels import AREAS, COURIERS  # noqa: E402

SPEC = {c["name"]: (c["prefix"], c["digits"]) for c in COURIERS}
POSTAL_ROUTE = {a[2]: a[3] for a in AREAS}
CONDITIONS = {"clean", "blurred", "glare", "crumpled", "water", "torn",
              "double_label"}


def main(samples=None):
    samples = samples or os.path.join(HERE, "..", "samples")
    truth = json.load(open(os.path.join(samples, "ground_truth.json")))
    errors = []
    for e in truth:
        f = e["file"]
        if not os.path.exists(os.path.join(samples, f)):
            errors.append("%s: image missing" % f)
        prefix, digits = SPEC[e["courier"]]
        tn = e["tracking_number"]
        if not tn.startswith(prefix) or len(tn) != len(prefix) + digits \
                or not tn[len(prefix):].isdigit():
            errors.append("%s: tracking %s violates %s format" % (f, tn, e["courier"]))
        if e["postal_code"] not in e["address"]:
            errors.append("%s: postal code not in address" % f)
        if e["label_condition"] not in CONDITIONS:
            errors.append("%s: unknown condition %s" % (f, e["label_condition"]))
        if e["label_condition"] == "double_label" \
                and e.get("expected_decision") != "REVIEW_NEEDED":
            errors.append("%s: double_label without REVIEW_NEEDED" % f)
        route = e["route"]
        if len(set(route)) != 3:
            errors.append("%s: route has repeated hop %s" % (f, route))
        if route[-1] != POSTAL_ROUTE.get(e["postal_code"]):
            errors.append("%s: route dest %s != postal area %s"
                          % (f, route[-1], e["postal_code"]))
        if not e["recipient_phone"].startswith("0812-0000-"):
            errors.append("%s: non-dummy phone" % f)
    counts = Counter(e["label_condition"] for e in truth)
    print("%d entries, conditions: %s" % (len(truth), dict(counts)))
    if errors:
        print("FAIL (%d):" % len(errors))
        for err in errors:
            print(" -", err)
        return 1
    print("PASS: ground truth internally consistent")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))
