# Burlingame, SB 79 and the Broadway station

Code and data behind the charts for "How Burlingame is dodging California's transit housing law."

Charts (`output/<name>.png`, `output/social-<name>-4x5.png`):

- `station-designs`: Caltrain's March 2025 estimates of total project cost for the 4 Broadway grade separation designs
  (center platform, side platforms, side platforms with the station deferred, no station), if construction began in 2026.
- `land-value`: the $23M cost of leaving room for a future platform, against the land value SB 79 zoning would add
  within 1/4 mile of the Broadway platforms if a station with weekday trains brought it under the law: one range
  without single-family and duplex lots ($238M–324M), one with all eligible lots ($403M–547M), each from $53k to $72k
  per added home.
- `og-image.png`: 1200×630 link preview.

## Inputs

- `data/station_designs.csv`: hand-entered from the approved minutes of the Burlingame City Council meeting of
  March 3, 2025, item 11a (Caltrain's Robert Barnard presenting 4 "value engineering" packages):
  https://burlingameca.granicus.com/DocumentViewer.php?file=burlingameca_afbd66440c487d3c463ef527e4853acb.pdf&view=1
- `data/broadway_sb79_parcels.csv`: parcels within 1/4 mile (1,320 ft, nearest parcel edge to a platform access point)
  of the Broadway platforms, from the City of Burlingame GIS (`gisservices.burlingame.gov`, Parcels_Landuse layer, loaded
  2026-12-01), with access points from OpenStreetMap platform footways (checked against Caltrain GTFS, Nov 2026).
  `ring` is `adjacent` within 200 ft, else `quarter`. `acres_geom` is each parcel polygon's area.
- Current maximum densities (du/acre) in `model/land_value.py`: Burlingame Municipal Code ch. 25.10 (R-1 8, R-2 20,
  R-3 50, R-4 80), 25.14 (BRMU 50, CMU 20), 25.12 (C-1 and BFC allow no residential use), as of Oct 2026.
- Value per added home, in `model/land_value.py`: community-amenity appraisals commissioned by Menlo Park (Fabbro, Moore
  & Associates, 2020), each valuing the same Bayfront parcel entitled at 30 du/acre and at ~100 du/acre:
  - Menlo Uptown, $45.9M (145 units) vs $63.7M (483): $52,663 per added unit
  - Menlo Portal, $34.1M (96) vs $51.2M (335): $71,548
  - 111 Independence Dr, $8.6M (28) vs $13.7M (105): $66,234

## Method

`../.venv/bin/python model/land_value.py` writes `data/broadway_land_value.csv` and `data/zone_capacity.csv`.
Added homes on each eligible parcel = SB 79 capacity (120 du/acre; 160 within 200 ft) minus capacity at the current
zoning maximum. Low estimate: excludes R-1 and R-2 parcels and uses $52,663 per added home ($238M). High estimate: all
eligible parcels at $71,548 ($547M).

## Limitations

- Capacity is zoning on paper, not a forecast of what gets built. The high end counts single-family lots.
- The value per added home comes from 3 appraisals of Menlo Park industrial land in 2020, not Burlingame, and is in 2020
  dollars. It is the marginal value of the added density, which is lower than the average land cost per unit.
- Heights near SFO are limited by the airport land use plan, which SB 79 projects must follow; not applied here.
- Parcel areas are summed per polygon; merging overlapping polygons gives 85 acres instead of 86.
- A station with weekday trains was never committed by Caltrain. The estimate is what the zoning would be worth if one ran.
- A July 2025 Caltrain committee slide lists the side-platform package at $661M, not the $679M in the council minutes;
  the chart uses the minutes.

## Running

```
../.venv/bin/python model/land_value.py
../.venv/bin/python charts/charts.py --social
```
