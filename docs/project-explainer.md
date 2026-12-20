# iForager project explainer

A living document. It describes what the model is for, what it uses, how it works, and why it is built the way it is. Update it whenever a decision is made, and bump the version.

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-13 | First draft: goal, data sources, early design decisions. |
| 0.2 | 2026-12-13 | First target changed from morels to chicken of the woods (D-005); model extent is one EPA Level III ecoregion (D-006); target-group background accepted (D-002). |
| 0.3 | 2026-12-14 | Added section 7: future work (private find logger, privacy stance). |
| 0.4 | 2026-12-14 | Climate source is PRISM (D-007). NLCD land cover added (D-008). |
| 0.5 | 2026-12-19 | Pilot is morels again, as a where-and-when model with weather windows (D-009). Co-occurring species kept as features, built to avoid leakage; indicator hosts added (D-010). |
| 0.6 | 2026-12-19 | Study extent: four adjacent Level III ecoregions around Ohio (D-011), from the data screen. |
| 0.7 | 2026-12-20 | Great Morel sightings reports added as an independent check on season timing only (D-012). |

Related docs:
- [decision-checklist.md](decision-checklist.md): decisions and tasks still open.
- [decision-log.md](decision-log.md): one entry per decision, with alternatives, rationale and evidence.

---

## 1. Goal

Predict the probability that a foragable species occurs at a site, so that new, unvisited foraging spots can be identified.

- **First target:** morels (*Morchella*, genus level) in one region (D-009). Region: four adjacent EPA Level III ecoregions around Ohio (Western Allegheny Plateau, Eastern Corn Belt Plains, Erie Drift Plain, Southern Michigan/Northern Indiana Drift Plains; D-011), chosen after a [data screen](data-screen/README.md) of *Morchella* and *Laetiporus*.
- **Where and when:** the model predicts where morels are fruiting *on a given date*, using the weather leading up to it, not only where they can grow (D-009).
- **Later targets:** chicken of the woods (the earlier pilot, D-005), chanterelles, black trumpets, ramps, berries.
- **Output:** a relative suitability surface over the region for a chosen date, shown as a map. Format: **TBD**.

A note on what the output means: with presence-only data the model estimates *relative* likelihood of occurrence, not a true probability of finding the species on a given visit. Section 5 explains why.

## 2. Origin

The idea started as a bootcamp project ("FungAI"): k-means clustering on the relative abundance of co-occurring species near each site, then labeling each cluster by its majority species. iForager keeps the core intuition (the community of species around a site says something about its habitat) and reframes the method. See decision D-001. The co-occurrence idea is back as a feature set (D-010), on the advice of a mycologist: species that respond to the same habitat and weather may reveal microhabitat the environmental layers can't see.

## 3. Data sources

| Data | Source | Access | What we use it for |
|---|---|---|---|
| Species occurrences | iNaturalist, GBIF | GBIF occurrence download API (bulk, citable DOI) or iNaturalist API (small or recent pulls). iNat research-grade records also flow into GBIF, so expect duplicates. | Target species presences; dated background points; co-occurring species surface (D-010) |
| Indicator hosts | USFS tree species maps (product **TBD**) | USFS / FIA raster downloads | Host tree layers for morels: elm, ash, apple, tulip poplar (D-010) |
| Soil | USDA NRCS SSURGO / gSSURGO | Soil Data Access (SQL web service) or gSSURGO gridded downloads. Web Soil Survey is the interactive front end, not the pipeline route. | Soil properties (e.g. pH, drainage class, texture, organic matter). Exact set **TBD** |
| Terrain | USGS 3DEP DEM | 3DEP downloads or The National Map services | Elevation, slope, aspect (and derived features **TBD**) |
| Climate | PRISM, 800 m (D-007) | PRISM FTP / web service (Cloud Optimized GeoTIFFs) | Daily data for weather windows before each record date (cumulative rainfall, growing degree-days; D-009); 1991–2020 normals as habitat context |
| Land cover | USGS Annual NLCD, 30 m, 1985–2025 (D-008) | USGS EROS / MRLC bulk download | Share of each land-cover class within a buffer, matched to the observation year |
| Morel timing reports | The Great Morel sightings maps (D-012) | Map export (GeoJSON / KML), **only with the owner's written consent**, which the site's terms require | Independent check of predicted season onset. Not used as presences: pins are by zip or town, unverified, and have no matching background |
| Climate (fallback) | NOAA NCEI Climate Data Online station data | CDO API | Only if gridded data falls short |

Versions, extents and resolutions of each source are **TBD**, and get recorded here once a region is chosen.

## 4. How it works (planned)

1. **Collect occurrences** for the target species and for a reference group of related taxa in the region, with dates.
2. **QC occurrences** (quality grade, coordinate uncertainty, duplicates, dates, taxonomy). Rules **TBD**.
3. **Pick background points** from the reference group: fungi observed in the morel season (target-group background; see D-002). Each keeps its date.
4. **Define the sampling unit**: a site on a date (grid cell or radius buffer around a point **TBD**).
5. **Build features** for each unit: static habitat (soil, terrain, land cover, indicator hosts) and weather windows before the date (e.g. rain over the prior 2 to 4 weeks, growing degree-days since 1 January). Co-occurring species come from a smoothed surface built only from other years or folds (D-010).
6. **Split data spatially and in time**, so that train and test sites are not neighbors and whole years are held out (see D-004, D-009).
7. **Train and compare models**, starting with a simple baseline. Candidates **TBD**.
8. **Evaluate** with metrics suited to presence-background data. Metrics **TBD**.
9. **Predict** over the region and produce a map.

## 5. Decisions so far

Full entries are in [decision-log.md](decision-log.md). Summary:

- **D-001: supervised probabilistic classifier instead of k-means.** We know which sites have the target species, so we have labels. Clustering ignores those labels and then guesses them back from majority votes. A supervised classifier learns directly from them and gives a score per site that can be evaluated.
- **D-002: target-group background as pseudo-absences.** iNaturalist is presence-only (nobody records "no chicken of the woods here") and observer-biased (records pile up near roads, trails and cities). Drawing background points from observations of similar taxa (e.g. other fungi) gives background with the same observer bias as the presences, so the model learns habitat rather than where people go. **Accepted.** Starting group: fungi observed in the target's season in the same region; exact group **TBD** after the data screen. A random-background model is fit alongside as a check.
- **D-003: start narrow.** One species, one region, end to end, before expanding to other species or regions.
- **D-004: spatial cross-validation is a priority.** Nearby sites share habitat and observers, so a random split lets the model "see" the test set during training and overstates performance. Exact method **TBD**.
- **D-005: chicken of the woods first.** Superseded by D-009.
- **D-006: model extent follows EPA Level III ecoregions,** picked after a data screen. Amended by D-011.
- **D-007: PRISM is the only climate source.** It is finer than WorldClim, covers the same years as iNat, and has daily data for weather windows.
- **D-008: NLCD land cover** as buffered class shares, matched to the observation year. Buffer radius **TBD**.
- **D-009: morels as the pilot, with a where-and-when model.** Morels fruit in a short, weather-triggered spring window, so cumulative rain and warming should carry strong signal. Bias toward places near people is fine in the output (foragers search there), but not in the model, so target-group background stays. Validate on held-out regions and held-out years.
- **D-010: co-occurring species kept, built to avoid leakage.** Indicator hosts (elm, ash, apple, tulip poplar) become habitat layers. Other iNat species become a smoothed surface from other years or folds, so the model never sees the walk that found the morel. Kept only if they beat the hosts-only model.
- **D-011: study extent is four adjacent ecoregions around Ohio** (70, 55, 61, 56): 1,037 clean morel presences, enough for each held-out year in 2023–2026, and a natural leave-one-ecoregion-out CV design. One ecoregion alone had too few records per year.
- **D-012: Great Morel sightings check timing only.** Self-reported first-sighting dates show the spring front moving north each year, from people outside iNat. Too coarse (zip or town) and too unverified to use as presence points, and there is no matching background to correct their effort bias.

## 6. Known risks and limitations

- **Observer bias:** sampling effort is uneven. D-002 reduces it but does not remove it.
- **Spatial autocorrelation and leakage:** handled by D-004 once designed.
- **Co-occurrence features may leak observer behavior:** a site with many records of other species is also a site people visit often, and species from the same walk as the morel mostly record effort. Handled by how the features are built (D-010) and tested by ablation.
- **Sparse, secretive morel data:** morel hunters often hide or obscure locations. The data screen found that only 37% of US morel records are clean, and about a third are obscured. That is why the extent covers four ecoregions (D-011).
- **Temporal overcorrection:** if rain brings out all fungi and their observers, a date-matched fungi background cancels part of the rain signal. Compare with a background drawn at random in time (D-009).
- **Presence-only output is relative:** scores rank sites; they are not calibrated probabilities of finding morels on a visit.
- **Taxonomy:** *Morchella* species are hard to tell apart, so modeling at genus level is likely. **TBD**.

## 7. Future work / roadmap

**Private find logger.** An app or tool for recording foraged finds, similar to iNaturalist but private by default: finds are never made public.

- Records GPS location, date, species, photos, and notes on conditions and quality of the find.
- Optional link to iNaturalist to get help with identification, without publishing the location.
- Useful on its own, with no model attached: keeping track of spots and the time windows when they produce. So it can be built alongside the model rather than after it.

**Logged finds as training data.** Finds logged with this tool, including searches that turned up nothing, would be true presence/absence data from known search effort. That could supplement or validate the model and partly sidestep iNaturalist's observer bias (D-002).

**Privacy stance (Cassi, 2026-12-13):** find locations are never made public, but logged data may be used to train the model. Privacy is designed in from the start.

**Open question: keeping predictions from leaking spots.** A model trained on private finds could reveal them through its output (e.g. a sharp hot spot exactly on a logged patch). Options to weigh:
- Coarsen the public output resolution so no single spot stands out.
- Use private data only in a personal model whose maps only the owner sees; the public model uses public data only.
