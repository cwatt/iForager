# Data screen: morels and chicken of the woods (2026-12-19)

Screens US GBIF records for *Morchella* (morels, now the pilot) and *Laetiporus* (chicken of the woods) by state, region and EPA Level III ecoregion, to choose the study extent (D-006). All tables here are reproducible with the scripts in `scripts/` (see "How to rerun").

## Definitions

- **Season.** Set from the US month distribution of each genus: morels March–June (88% of records), chicken of the woods May–November (96%).
- **Target group (effort proxy).** All fungi (GBIF kingdom 5) recorded in the same season and area, as in D-002. "Per 1,000 fungi" means target records per 1,000 in-season fungi records. It is a rough relative-abundance index: how often fungi observers there report the target.
- **Clean presence.** iNaturalist research grade, 2015 or later, in season, coordinate uncertainty known and ≤ 1 km. iNat's obscured records reach GBIF with roughly 20–30 km uncertainty, so this cut removes them.
- Records pulled: 15,518 morel and 45,406 chicken of the woods records with coordinates (GBIF, 2026-12-19).

## 1. Prediction vs. outcome

Cassi's prediction: the East Coast, Midwest and West Coast have the most records, arid regions have very few or none, and the coasts beat the Midwest because they have more people.

![regions](regions.png)

| | Chicken of the woods | Morels |
|---|---|---|
| Raw records | East Coast 19.0k > Midwest 11.5k > West Coast 10.6k | **Midwest 4.7k** > West Coast 4.1k > East Coast 3.4k |
| Per million people | West 206 > Midwest 166 > East 156 | West 79 > Midwest 68 > East 28 |
| Per 1,000 in-season fungi | West 17.4 > East 15.7 > Midwest 13.6 | **Midwest 17.5** > West 14.5 > East 8.2 |
| Arid / Mountain West | 158 records, 0.6 per 1,000 fungi | 827 records, 9.7 per 1,000 fungi |

- **Right:** the three big regions dominate, and for chicken of the woods the arid West is nearly empty. That gap is biology, not missing observers: the arid West has about 250,000 in-season fungi records and only 149 *Laetiporus* among them.
- **Partly right:** the East Coast leads chicken of the woods on raw counts, and population explains that. Once you divide by fungi-observing effort, the three regions are within about 25% of each other.
- **Wrong for morels:** the Midwest leads on raw counts and on effort-normalized rate, and the East Coast is last of the three. Morels are a Midwest thing (Michigan, Ohio, Indiana), and population density doesn't overcome that. Morels also aren't absent from the arid West: they fruit in Utah and the mountains (burn morels), at about 10 per 1,000 fungi.

The lesson for the model: raw counts mostly track people. Dividing by target-group effort changes the ranking, which is the D-002 logic seen at the scale of whole regions.

## 2. Record quality

| | Chicken of the woods | Morels |
|---|---|---|
| iNat research grade | 94% | 81% |
| Coordinate uncertainty ≤ 1 km | 66% | **41%** |
| Uncertainty > 10 km (mostly obscured) | — | 36% |
| Clean presences overall | 62% | **37%** |

Morel hunters hide their spots, and the data shows it: about a third of morel records are obscured, roughly three times the rate for chicken of the woods. That cuts usable morel presences to about 5,700 across the country.

**A point for the where-and-when model:** an obscured record (about 20 km uncertainty) is useless for fine-scale habitat but still says *a morel fruited in this area during this week*. Weather from PRISM (800 m to 4 km) varies slowly over 20 km. So obscured records could feed a coarse timing model even though they can't feed the habitat model. That is a decision for later, not part of this screen.

## 3. Ecoregions

![ecoregions](ecoregions.png)

Morels are the limiting taxon, so the ranking below is by clean morel presences. Full tables: [ecoregions.csv](ecoregions.csv), [ecoregions-both.csv](ecoregions-both.csv), [ecoregion-years.csv](ecoregion-years.csv).

| L3 | Ecoregion | Clean morels | Morels per 1k fungi | Years with ≥30 clean morels | Top observer's share | Clean chicken of the woods |
|---|---|---|---|---|---|---|
| 70 | Western Allegheny Plateau (OH/PA/WV/KY) | **386** | 25.3 | 6 | 13% | 1,053 |
| 64 | Northern Piedmont (PA/NJ/MD/VA) | 328 | 9.9 | 7 | 3% | 2,097 |
| 56 | S. Michigan / N. Indiana Drift Plains | 265 | 44.4 | 3 | 17% | 817 |
| 6 | Central California Foothills and Coastal Mtns | 246 | 9.6 | 3 | 3% | 2,693 |
| 55 | Eastern Corn Belt Plains (OH/IN) | 236 | 24.4 | 3 | 3% | 924 |
| 71 | Interior Plateau (KY/TN) | 205 | 16.9 | 2 | **31%** | 634 |
| 2 | Puget Lowland | 203 | 25.2 | 2 | **26%** | 157 |
| 61 | Erie Drift Plain | 150 | 25.4 | 1 | 8% | 811 |

**Held-out-year validation.** Morel records have grown fast: most of them are from 2023 onward. In ecoregion 70, the clean counts by year are 27 (2022), 43, 58, 81 and 65 (2026). One ecoregion alone can hold out a year with roughly 40–80 test presences for 2023–2026, and not much before that. The Ohio-area block (70 + 55 + 61 + 56) has 79, 143, 126, 175 and 232 for 2022–2026.

**Observer concentration.** In ecoregions 71 and 2, one person made over a quarter of the clean morel records. The model could learn that person's favorite woods. This also argues for grouping CV folds by observer, or capping records per observer.

## 4. Ecoregion options (Cassi decides)

1. **Western Allegheny Plateau (70) alone.** Most clean morels of any single ecoregion (386), and a high morel rate per 1,000 fungi, so morels there are actually common, not just heavily searched. Keeps D-006 as written. The risk is thin data for a where-and-when model: about 60–80 presences per held-out year, and 13% of records come from one observer.
2. **The Ohio-area block: 70 + 55 + 61 + 56 (Allegheny Plateau, Eastern Corn Belt, Erie Drift, S. Michigan/N. Indiana).** These four are adjacent and have 1,037 clean morels, 3,605 clean chicken of the woods, and 126–232 morels a year for 2023–2026. The block spans a north–south spring gradient, which gives a timing model the weather contrast it needs to learn from. This amends D-006 (several Level III ecoregions instead of one), and the habitats differ: forested plateau versus farmland with woodlots. The ecoregion label becomes a feature or a CV block instead of a constant.
3. **Northern Piedmont (64).** The most even yearly counts (7 years with ≥30) and the least observer concentration, and the strongest chicken of the woods data. But its morel rate is low (9.9 per 1,000), it's heavily urban (Philadelphia to D.C.), and only 38% of its morel records are precise.

**Recommendation: option 2.** A model of where *and when* needs more presences than a habitat model, because each held-out year has to have enough records to score. The block gives about 3 times the data of option 1, and spatial CV can leave one ecoregion out at a time, which tests transfer to new habitat. If Cassi prefers to keep D-006 strict, option 1 is the fallback, with option 2 as the first planned expansion.

## How to rerun

```
python scripts/fetch-state-facets.py
python scripts/fetch-occurrences.py morchella 2594601
python scripts/fetch-occurrences.py laetiporus 2542160
python scripts/fetch-ecoregion-counts.py <us_eco_l3.shp> morchella 2594601 3-6
python scripts/fetch-ecoregion-counts.py <us_eco_l3.shp> laetiporus 2542160 5-11
python scripts/analyze-data-screen.py <us_eco_l3.shp>
```

EPA Level III shapefile: https://dmap-prod-oms-edc.s3.us-east-1.amazonaws.com/ORD/Ecoregions/us/us_eco_l3.zip. Raw pulls land in `data/raw/` (gitignored).

Caveats: ecoregion effort counts use simplified polygons (about 2–10 km tolerance, small islands dropped), and the same polygon is used for the target and the fungi counts, so the ratio holds up. Clean-presence counts use an exact join to the full-resolution polygons. State populations are 2020 Census figures entered by hand (`scripts/state-population.py`).
