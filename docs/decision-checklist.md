# Decision checklist

Open decisions and tasks. When a decision is made, tick it, add an entry to [decision-log.md](decision-log.md), and update [project-explainer.md](project-explainer.md).

## Scope

- [x] **Study region.** Four adjacent EPA Level III ecoregions around Ohio: 70, 55, 61 and 56 (D-011, amends D-006). Data screen in [data-screen/README.md](data-screen/README.md).
- [x] **Pilot species and framing.** Morels, as a where-and-when model (D-009, supersedes D-005).
- [ ] **Target taxon level.** *Morchella* genus (leaning; species are hard to tell apart and iNat IDs below genus are uneven) vs. a species group (e.g. yellow vs. black morels, which may differ in hosts and timing).
- [ ] **Date range** of occurrences to include. Needs enough years with records to hold out whole years.
- [ ] **Use of obscured records.** About a third of morel records are obscured (about 20 km uncertainty). They can't inform habitat, but they could inform a coarse timing model. See the data screen.
- [ ] **Observer concentration.** In some ecoregions, one person made 13–31% of the clean morel records. Consider grouping CV folds by observer, or capping records per observer.
- [ ] **Morel season window** per region, set from the data. It also defines the target group's season (D-002).

## Sampling unit and features

- [ ] **Sampling unit.** A fixed grid (each cell is one row; simple and maps directly to output) vs. a radius buffer around each point (closer to how a forager thinks about a spot, but buffers overlap).
- [ ] **Grid cell size or buffer radius.** Trade-off between matching covariate resolution and having enough records per unit.
- [ ] **Co-occurrence surface (D-010).** Smoothed density vs. two-stage indicator-species model; smoothing bandwidth; which species; presence/absence vs. counts (Cassi leans presence/absence). Built only from other years or CV folds.
- [ ] **Co-occurrence bias check.** Confirm these features capture habitat, not just how heavily a place is visited (e.g. normalize by target-group effort).
- [ ] **Indicator hosts (D-010).** Host list (elm, ash, apple, tulip poplar to start) and the source raster.
- [ ] **Ablation plan.** Environment only vs. + hosts vs. + hosts + co-occurrence, under spatial and temporal CV.
- [ ] **Feature list** for soil, terrain and climate.

## Spatial leakage

*Data leakage* is when information about the test set gets into training, so the evaluation score is better than real-world performance. In spatial data this happens when train and test points sit close together: they share soil, climate, neighboring species and even the same observers, so the model is graded on near-copies of what it trained on. Overlapping buffers make this worse, because one patch of ground can feed features into both a training row and a test row.

- [ ] **Temporal CV.** Hold out whole years (D-009), combined with spatial blocks. Feasibility depends on records per year from the data screen.
- [ ] **Spatial CV scheme.** Candidates: leave one of the four Level III ecoregions out (D-011), or hold out whole Level IV ecoregions. Options include spatial block CV (split the region into blocks, hold whole blocks out), buffered leave-one-out, or environmental clustering.
- [ ] **Block size.** Ideally at least the distance over which residuals stay correlated (estimate from a variogram or similar).
- [ ] **Buffer exclusion.** Drop training points within some distance of test points so buffers cannot overlap across the split.
- [ ] **Feature leakage check.** Make sure no feature is computed using the target's own presence (e.g. co-occurrence counts that include the morel record itself).

## Occurrence data QC

- [ ] Quality grade (e.g. iNaturalist research grade only?).
- [ ] Maximum coordinate uncertainty; handling of obscured or missing uncertainty.
- [ ] Duplicate removal, including iNat records that also appear in GBIF.
- [ ] Date range and missing dates.
- [ ] Taxonomy: synonyms and name changes, mapped to one backbone (e.g. GBIF backbone).
- [ ] Spatial thinning (one record per cell or per distance) to reduce clustering.

## Background points

- [ ] **Target group.** Which taxa count (all fungi? macrofungi only?), limited to the target's observation season, which is set per region from the data.
- [ ] **Number of background points** and ratio to presences.
- [ ] **Exclusions.** Whether background points can fall in cells with a presence.

- [x] **Indicator-species features.** Kept, as hosts plus a leakage-safe co-occurrence surface, tested by ablation (D-010). Construction details are open under "Sampling unit and features".
- [ ] **Background in time.** Check for temporal overcorrection: compare the date-matched fungi background with a background drawn at random in time (D-009).

## Covariate processing

- [x] Choose the climate source: PRISM (D-007). WorldClim was rejected, and Daymet is held in reserve.
- [x] Add land cover: Annual NLCD, as buffered class shares matched to the observation year (D-008).
- [ ] NLCD buffer radius (starting point: 250 m), tied to the coordinate-uncertainty cutoff.
- [ ] **NLCD ablation.** Compare the model with and without NLCD to check that the developed classes aren't standing in for observer effort.
- [ ] Common resolution, projection (CRS) and extent; resampling method per layer.
- [ ] Missing data and edge handling (e.g. SSURGO gaps, water, urban areas).
- [ ] Correlated features: check collinearity and decide what to drop or combine.
- [x] **Temporal alignment of climate.** Use weather windows before each record date, not normals alone (D-009). Background points keep their own dates.
- [ ] **Weather window features.** Window lengths for cumulative rainfall; growing degree-days (base temperature and start date); whether to add a soil temperature proxy.

## Modeling

- [ ] **Candidate models to compare.** For example: logistic regression (baseline, interpretable), random forest or gradient boosting (non-linear, interactions), MaxEnt (standard for presence-background data).
- [ ] Class weighting or background weighting.
- [ ] Hyperparameter tuning inside the spatial CV, not outside it.

## Evaluation

- [ ] **Metrics.** AUC is the default but is limited with presence-background data: background is not true absence, so AUC measures presence vs. background, not presence vs. absence. Consider alongside it the Boyce index, precision at top-k sites, and calibration.
- [x] **Independent timing check.** Great Morel sightings reports validate predicted season onset only, not location (D-012).
- [ ] **Great Morel permission.** The site's terms forbid downloading or data mining without the owner's written consent (D-012). Email the owner; no download until they agree. From 2027 the site keeps only two years of maps, so ask soon and ask about older years too.
- [ ] **Onset definition for D-012.** Which percentile of report dates, minimum reports per area-year, and the comparison scale (ecoregion, ~50 km grid, or latitude band).
- [ ] **Calibration.** Decide whether outputs are reported as relative scores or calibrated probabilities.
- [ ] **Ground truth.** Optional field check of predicted hot spots.

## Output

- [ ] **Map format.** For example a GeoTIFF raster, an interactive web map, or a ranked list of sites.
- [ ] **Uncertainty.** How to show it on the map.

## Setup tasks

- [ ] Repo structure, environment (polars, vega-altair, geospatial libraries), and data folder conventions.
- [ ] GBIF account for the download API.

## Future work

- [ ] **Private find logger.** Scope a private-by-default app for logging finds (GPS, date, species, photos, optional iNaturalist ID link, notes). Can run in parallel with the model. See explainer section 7.
- [x] **Logged finds as training data.** Yes in principle (Cassi, 2026-12-13): locations never public, but logged finds and empty searches may train the model.
- [ ] **Stop predictions leaking private spots.** E.g. coarsen output resolution, or use private data only in a personal model. See explainer section 7.
