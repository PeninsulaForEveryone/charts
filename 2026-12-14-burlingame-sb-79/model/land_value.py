"""Estimate the land value SB 79 zoning would add within 1/4 mile of Broadway station if it had weekday trains.

Added homes per parcel = SB 79 capacity (120 du/ac; 160 within 200 ft) minus capacity under current zoning.
Value per added home: paired Menlo Park community-amenity appraisals (Fabbro, Moore & Associates, 2020), which value
the same parcels entitled at 30 du/ac and at ~100 du/ac; the difference divided by the added units.
usage: python model/land_value.py"""
import csv
from collections import defaultdict
from pathlib import Path

POST = Path(__file__).resolve().parent.parent
CURRENT = {"R1": 8, "R2": 20, "R3": 50, "R4": 80, "BRMU": 50, "CMU": 20, "C1": 0, "BFC": 0}  # du/ac, Burlingame Municipal Code ch. 25.10, 25.12, 25.14
SB79 = {"adjacent": 160, "quarter": 120}
# (site, value at base $, units at base, value at bonus $, units at bonus)
APPRAISALS = [("Menlo Uptown", 45.9e6, 145, 63.7e6, 483),
              ("Menlo Portal", 34.1e6, 96, 51.2e6, 335),
              ("111 Independence", 8.6e6, 28, 13.7e6, 105)]
per_added = {s: (vb - va) / (ub - ua) for s, va, ua, vb, ub in APPRAISALS}
lo, hi = min(per_added.values()), max(per_added.values())

rows = [r for r in csv.DictReader(open(POST / "data/broadway_sb79_parcels.csv")) if r["sb79_eligible_zoning"] == "yes"]
by = defaultdict(lambda: [0.0, 0.0, 0.0])  # acres, current units, sb79 units
for r in rows:
    a = float(r["acres_geom"])
    b = by[r["zone"]]
    b[0] += a; b[1] += a * CURRENT[r["zone"]]; b[2] += a * SB79[r["ring"]]

def summary(zones, label):
    acres = sum(by[z][0] for z in zones); cur = sum(by[z][1] for z in zones); new = sum(by[z][2] for z in zones)
    added = new - cur
    return dict(scenario=label, acres=round(acres, 1), current_units=round(cur), sb79_units=round(new),
                added_units=round(added), value_low_m=round(added * lo / 1e6), value_high_m=round(added * hi / 1e6))

out = [summary(list(by), "All land zoned for homes or businesses"),
       summary([z for z in by if z not in ("R1", "R2")], "Excluding single-family and duplex zones")]
for s, v in per_added.items():
    print(f"{s}: ${v:,.0f} per added home")
for o in out:
    print(o)
with open(POST / "data/broadway_land_value.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=out[0].keys()); w.writeheader(); w.writerows(out)
with open(POST / "data/zone_capacity.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["zone", "acres", "current_max_du_ac", "current_units", "sb79_units"])
    for z, (a, c, n) in sorted(by.items()):
        w.writerow([z, round(a, 2), CURRENT[z], round(c), round(n)])
