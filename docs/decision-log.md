# Decision log

One entry per decision. Each records the decision, the alternatives considered, the rationale, and the evidence. Newest entries go at the bottom. Entries are not edited after the fact; a reversed decision gets a new entry that points back.

Status values: **proposed** (recommended, not yet confirmed by Cassi), **accepted**, **superseded**.

---

## D-001: Supervised probabilistic classifier instead of k-means clustering

- **Date:** 2026-12-13
- **Status:** accepted
- **Decision:** Frame the task as supervised classification (species distribution modeling): predict a score for "target species present" from site features.
- **Alternatives:**
  - k-means on co-occurrence relative abundance, then label each cluster by its majority species (original bootcamp approach).
  - Unsupervised clustering as an exploratory step only, alongside a supervised model.
- **Rationale:** We already know where the target species was observed, so we have labels. k-means throws them away, finds groups by similarity alone, and then guesses labels back by majority vote, so clusters need not line up with where morels grow. A supervised model learns the link between features and presence directly, gives a per-site score, and can be evaluated with held-out data.
- **Evidence:** Standard practice in species distribution modeling. Validate once a baseline exists.

## D-002: Target-group background points as pseudo-absences

- **Date:** 2026-12-13 (proposed), accepted 2026-12-13
- **Status:** accepted
- **Decision:** Use observations of related taxa (the "target group") as background points, rather than random points across the region. For chicken of the woods (D-005), the starting target group is fungi observed in the same region during the target's observation season, with the season set from the data. Exact taxa, season window and number of background points are set after the data screen. A random-background model is also fit as a sanity check.
- **Alternatives:**
  - Random background points across the region.
  - Bias grid: sample background from a smoothed density of target-group records (copes better with sparse data, adds a bandwidth choice).
  - Bias covariates (e.g. distance to roads, population) in training, held constant at prediction (Warton et al. 2013).
  - Spatial thinning of presences (complements the above, does not replace them).
- **Rationale:** iNaturalist has no absences and is biased toward accessible places. Presence records follow roughly habitat × effort. Maxent or logistic presence-vs-background estimates the ratio of presence density to background density. With random background, effort stays in that ratio, so the model partly learns access. With target-group background, background also follows effort, so effort cancels and the remaining signal is closer to habitat. This works only if the target group shares the target's effort pattern, which is why the group is limited to the same season.
- **Known risks:**
  - Overcorrection: people search where fungi grow, so a target group that shares the target's habitat too closely also cancels real habitat signal.
  - Effort mismatch if the group is too broad (e.g. all-year fungi, or birders).
  - TGB models score lower AUC than random-background models. That reflects a harder, more honest comparison, not a worse model.
- **Evidence:** Phillips et al. (2009), *Ecological Applications*, on sample selection bias and target-group background. To check with this project's data: compare against the random-background model under spatial CV, and check whether the random-background map tracks roads and population.

## D-003: Start narrow

- **Date:** 2026-12-13
- **Status:** accepted (the choice of morels as the first species is superseded by D-005; "start narrow" still holds)
- **Decision:** One species (morels), one region, end to end, before adding species or regions.
- **Alternatives:** Model several species at once; start with a large region.
- **Rationale:** Gets a working pipeline and an honest baseline fast, and makes errors easier to trace.
- **Evidence:** Project instructions.

## D-004: Prioritize spatial cross-validation

- **Date:** 2026-12-13
- **Status:** accepted (method TBD)
- **Decision:** Evaluate with spatially separated train and test sets, not random splits.
- **Alternatives:** Random k-fold CV.
- **Rationale:** Nearby sites are similar (spatial autocorrelation). Random splits put near-copies of test points in training and inflate scores.
- **Evidence:** Roberts et al. (2017), *Ecography*, on cross-validation for structured data. Exact scheme is open in the checklist.

## D-005: Chicken of the woods as the first target species

- **Date:** 2026-12-13
- **Status:** superseded by D-009 (morels are the pilot again, now with a where-and-when model)
- **Decision:** Start with chicken of the woods (*Laetiporus* spp.) instead of morels. Likely modeled at genus level, because the eastern US has more than one species (*L. sulphureus*, *L. cincinnatus*) and iNat IDs below genus are uneven.
- **Alternatives:**
  - Morels (*Morchella* spp.), the original first target (D-003).
  - Pull occurrence data for several candidate species first, then pick the one with the best data.
- **Rationale:**
  - Morel hunters are secretive, so many morel records are likely obscured or never posted. A proof of concept needs enough usable records.
  - Chicken of the woods is bright orange and easy to spot, so casual observers log it, which should mean more records and less detection bias.
  - It fruits summer through fall, the same season as most iNat fungi records. That makes "fungi observed in the same season" a much better match for its observer effort as a target group (D-002) than it is for spring morels.
- **Known risks:**
  - It grows on host trees (often oaks), so the model may mostly learn a host-tree map.
  - Many records come from parks and street trees, which forest-only tree data (USFS/FIA) does not cover.
- **Evidence:** Reasoning only so far. Confirm in the data screen (record counts, share research grade, share obscured, positional accuracy and season window by state). Morels remain a later target.

## D-006: Model extent is one EPA Level III ecoregion

- **Date:** 2026-12-13
- **Status:** accepted (which ecoregion is TBD)
- **Decision:** Screen candidate states for data, then model within one EPA Level III ecoregion. Points are pulled by state (or polygon) and assigned to ecoregions by a spatial join with the EPA ecoregion polygons.
- **Alternatives:**
  - One state as the extent.
  - A state split by ecoregion.
- **Rationale:** The extent defines the "available environment" that the background is compared against. Ecoregion boundaries follow climate, geology, soils and vegetation, while state lines are arbitrary. Ecoregion data is free and well documented. Inside one Level III ecoregion, the ecoregion label is the same everywhere, so it sets the extent and is not a feature. The nested Level IV ecoregions are a candidate for spatial CV blocks (D-004).
- **Evidence:** EPA Level III and IV ecoregions of the continental US: https://www.epa.gov/eco-research/level-iii-and-iv-ecoregions-continental-united-states. The data screen will show which ecoregion has enough clean records.

## D-007: PRISM is the climate source, not WorldClim

- **Date:** 2026-12-13
- **Status:** accepted
- **Decision:** Use PRISM for all climate features. Compute any bioclim-style variables (e.g. temperature of the wettest quarter) from PRISM monthly data instead of downloading WorldClim's pre-built set. Daymet is not adopted for now, because PRISM's free daily 800 m data should also cover the pre-observation weather windows. Revisit Daymet only if PRISM falls short.
- **Alternatives:**
  - WorldClim 2.1 (global, about 1 km, 1970–2000 normals, 19 bioclim variables ready-made). This is what Barber et al. (2022) used.
  - PRISM as the main source, with WorldClim as a sensitivity check.
- **Rationale:**
  - Resolution and method: PRISM is 800 m and adjusts its interpolation for elevation, slope and aspect. Inside a single ecoregion (D-006) the climate gradients are small, so local detail matters more than global coverage.
  - Time window: PRISM normals cover 1991–2020, and PRISM also has monthly and daily time series. WorldClim's 1970–2000 window doesn't line up with iNat records, most of which are from after 2015.
  - License: WorldClim allows non-commercial use only and no redistribution, which could block the future find-logger app. PRISM's 800 m data has been free since March 2025.
  - Nothing is lost by skipping WorldClim: the bioclim variables are simple summaries of monthly temperature and precipitation.
- **Evidence:** WorldClim terms of use (https://worldclim.org/about.html). PRISM 800 m public release notice, 27 March 2025 (https://prism.oregonstate.edu/notices/notice_20250327.php). Barber et al. (2022), *Diversity and Distributions* 28:128–141, https://doi.org/10.1111/ddi.13442.

## D-008: Add NLCD land cover as a habitat feature

- **Date:** 2026-12-13
- **Status:** accepted (buffer radius TBD)
- **Decision:** Add USGS Annual NLCD land cover (30 m, lower 48 states, every year from 1985 to 2025, public domain) as a feature. Encode it as the share of each land-cover class within a buffer around each site (starting point: 250 m), using the NLCD year that matches the observation year.
- **Alternatives:**
  - Use the class of the single 30 m pixel under the point.
  - Skip land cover for now and rely on USFS/FIA tree rasters.
- **Rationale:**
  - *Laetiporus* decays wood, so the deciduous, evergreen and mixed forest classes should carry real signal.
  - NLCD covers non-forest land, which the forest-only FIA rasters miss (a known risk in D-005). Many chicken of the woods records are on urban and street trees, and the developed classes capture those settings.
  - Buffered shares instead of a single pixel: iNat coordinates are often off by hundreds of metres, so the one 30 m pixel under a point is mostly noise. A buffer matches the precision of the data.
  - The product is annual, so each record can be matched to the land cover of its own year.
- **Known risks:** The developed classes also track observer effort. Target-group background (D-002) should cancel most of this, because the background points are also concentrated near people. Check with an ablation: compare the model with and without NLCD under spatial CV, and see whether NLCD's contribution comes mostly from the developed classes.
- **Evidence:** Annual NLCD Collection 1.2 (https://www.usgs.gov/centers/eros/news/annual-nlcd-collection-12-now-available). Barber et al. (2022) used the UK equivalent, the Land Cover Map 2000.

## Note: lessons from Barber et al. (2022) for D-002

Not a decision. Barber et al. (2022) found that target-group background beat the other bias corrections they tested for 58 hoverfly species in Great Britain. It also overcompensated in poorly sampled areas, inflating suitability there. Their records came from a structured recording scheme with known effort, which is cleaner than iNat, so expect a smaller benefit here. Check the maps for inflated suitability in rural, little-visited parts of the ecoregion. The paper also tested bias covariates (human population density from GPWv4, and travel time to cities). That remains an alternative in D-002 and a candidate ablation.

## D-009: Morels as the pilot, with a where-and-when model

- **Date:** 2026-12-19
- **Status:** accepted (supersedes D-005; which ecoregion and the weather windows are TBD)
- **Decision:** Switch the pilot back to morels (*Morchella*, genus level) and make the model spatiotemporal: predict where *and when* morels are fruiting, not only where they can grow. Each row is a site on a date. Features are habitat (soil, terrain, land cover, indicator hosts) plus weather in the days and weeks before that date, such as cumulative rainfall and growing degree-days. Co-occurring species stay in as features, tested by ablation (D-010). Validate on held-out regions *and* held-out years.
- **Alternatives:**
  - Keep chicken of the woods first, then add morels. A simpler pipeline to learn on, but it delays the weather story, and *Laetiporus* fruits over a long season, so timing carries less signal.
  - Morels with location only (no timing). Fastest, but it drops the part of the idea that the domain expertise supports.
- **Rationale:**
  - Idea from Cassi's husband, a PhD mycologist. Morels have a short, weather-triggered fruiting window in spring, so cumulative rain and warming should carry strong signal. A where-and-when map is also more useful to a forager than a where-only map.
  - Bias toward places near people is fine in the *output*, because foragers search near roads and towns. It is not fine in the *model*: without effort correction it learns "where people post to iNat", not "where morels fruit", and ranks a busy park above a better, quieter woodlot. So target-group background (D-002) stays. It does not push predictions away from people; it stops the model treating "many people" as "many morels".
  - Target-group background suits a where-and-when model, because every background record has a date, so the same weather windows can be computed for presences and background alike.
- **Known risks:**
  - Sparser data. Morel hunters are secretive (the reason for D-005), so records may be few or obscured. The study region must have enough of them, in enough years, to hold out whole years.
  - Temporal overcorrection. If rain brings out all fungi, and all fungi observers, then a date-matched fungi background cancels part of the rain signal. The model then learns how morels respond to weather *relative to other fungi*. Check against a background drawn at random in time.
  - The spring target group is smaller than the summer-fall one, so the background may be thin. Set the window from the data.
  - D-008's rationale was written for a wood-decay fungus. NLCD still applies (forest type, disturbance, edges), but the buffer radius should be set for morels.
- **Evidence:** Domain expertise so far. The data screen now covers *Morchella* and *Laetiporus*, with counts per year, to check record numbers, the share obscured and whether holding out years is feasible.

## D-010: Keep co-occurring species as features, built to avoid leakage

- **Date:** 2026-12-19
- **Status:** accepted in principle (how the co-occurrence surface is built is proposed, not yet decided)
- **Decision:** Use other species in two ways. (1) **Indicator hosts** as habitat layers: trees linked to morels, such as dead or dying elms, ash, old apple orchards and tulip poplar, taken from tree species maps rather than from iNat. (2) **Co-occurring species** from iNat/GBIF, turned into a smoothed surface (e.g. kernel density or a two-stage indicator-species model) built only from records in earlier years or other CV folds. Compare three models: environment only, + hosts, + hosts + co-occurrence.
- **Alternatives:**
  - Raw co-occurrence features: species logged within a radius of each record, in the same time window.
  - Drop co-occurrence and rely on hosts and environment alone.
- **Rationale:**
  - Cassi's argument: species that respond to the same habitat and weather can act as sensors for microhabitat that the soil, terrain and climate layers can't see. That is the strongest case for keeping them, and the original bootcamp intuition (D-001).
  - Raw co-occurrence leaks in two ways. Species logged by the same person on the same walk mostly say "someone was out hunting fungi here", which is effort, not habitat. And at prediction time nobody has logged the species at an unvisited spot, so the feature is missing exactly where it is needed.
  - A surface built from other years or other folds is available everywhere, and the model never sees the walk that found the morel. Hosts avoid the iNat effort problem entirely.
- **Known risks:** Smoothing bandwidth is a new tuning choice. The surface still reflects where people look, so normalize it by target-group effort. Host maps are forest-only and may miss yard and orchard trees.
- **Evidence:** To test: the ablation above under spatial and temporal CV. The co-occurrence features earn their place only if they beat the hosts-only model on held-out regions and years.

## D-011: Study extent is a block of four adjacent Level III ecoregions around Ohio

- **Date:** 2026-12-19
- **Status:** accepted (amends D-006)
- **Decision:** Model the morel pilot over four adjacent EPA Level III ecoregions: Western Allegheny Plateau (70), Eastern Corn Belt Plains (55), Erie Drift Plain (61) and Southern Michigan/Northern Indiana Drift Plains (56). Together they cover about 252,000 km² of OH, IN, MI, PA, WV and KY. D-006's reasoning still holds (ecoregion lines follow habitat, state lines don't), but the extent is now a set of ecoregions instead of one. The ecoregion label is no longer constant, so it becomes a CV block (leave one ecoregion out) and, if useful, a feature.
- **Alternatives:**
  - Western Allegheny Plateau (70) alone: the most clean morels of any single ecoregion (386) and keeps D-006 as written, but has only about 40–80 presences per held-out year, and one observer made 13% of its clean records.
  - Northern Piedmont (64): the most even yearly counts and the least observer concentration, but a low morel rate (9.9 per 1,000 in-season fungi), mostly urban, and only 38% of morel records precise.
- **Rationale:**
  - A where-and-when model (D-009) has to score each held-out year on its own records. The block has 1,037 clean morel presences and 126–232 a year for 2023–2026, about 3 times what ecoregion 70 has alone.
  - It spans a north–south spring gradient, so the timing model sees a range of weather.
  - Four ecoregions give a natural spatial CV design (D-004): train on three and test on the fourth, which checks how well the model transfers to new habitat.
  - All four have high morel rates per unit of fungi-observing effort (18–44 per 1,000), so morels there are common, not just heavily searched.
  - Chicken of the woods is also well covered here (3,605 clean presences), so it can be added later without changing the extent.
- **Known risks:** The habitats differ: the forested plateau (70) versus farmland with woodlots (55, 56). That makes leave-one-ecoregion-out a hard test, and pooled scores can hide a poor fit in one ecoregion, so report scores per ecoregion. Records are concentrated in 2023–2026, so held-out-year validation before 2022 is weak.
- **Evidence:** Data screen, `docs/data-screen/README.md` (PR 6): GBIF pull on 2026-12-19, where a clean presence is iNat research grade, 2015 or later, March–June, and located to within 1 km.

## D-012: Do not use The Great Morel sightings

- **Date:** 2026-12-20
- **Status:** accepted (Cassi, 2026-12-20). Not used, as presences or for timing. The timing-only use below was considered and dropped.
- **Decision:** Do not use the sightings reports on The Great Morel (https://www.thegreatmorel.com/morel-sightings/). The option considered was an independent check on *when* the season starts: per area and year, compare the earliest report dates with the onset the where-and-when model (D-009) predicts. Cassi dropped it because the site's terms require the owner's written permission for any download, and the locations are zip codes or towns, not GPS.
- **Why dropped (Cassi):** the permission step is a real cost for a validation-only source, and the coarse locations limit what it can check. Validation of timing will come from held-out years of iNat records (D-009). Revisit only if the owner publishes the data openly or a timing check needs more than iNat gives.
- **Alternatives considered:**
  - Add the reports as presence points alongside iNat. More records, from many people who never use iNat. Rejected: locations are too coarse and the effort bias can't be corrected (below).
  - Ignore the site (chosen). Simplest; gives up a large non-iNat source of Midwest morel timing.
  - Timing check only, after asking the owner for permission (the original proposal; reasoning below).
  - Use the reports as training labels for the timing part of the model. Possible later, but then they can no longer serve as an independent check. Keep them held out for now.
- **Rationale for the timing-only proposal (kept for the record):**
  - **Location is too coarse.** Pins are placed by zip code or town name, not GPS. A zip code is typically tens of km², far coarser than the 1 km uncertainty cutoff used for presences (D-011), so the soil, terrain and land-cover features would describe the wrong ground.
  - **No way to correct effort bias.** Target-group background (D-002) needs records of other fungi made by the same kind of observer. The site only collects morels, so there is no matching background, and mixing its points in would bring back the "where people look" bias that D-002 removes.
  - **Unverified.** Reports are self-submitted, photos are optional (up to two), and species and identity are not checked. False positives matter more for location than for timing: one wrong pin adds a bad habitat row, while a wrong early date is easy to spot as an outlier against its neighbours.
  - **Timing is what it does well.** Every report has a date found, and the site runs a map per season, so it tracks the spring front moving north year by year. That is the signal the weather features are meant to predict.
  - **Independence.** It comes from different people and a different platform than iNat, so agreement between the model's predicted onset and the reported onset is stronger evidence than a score on held-out iNat records alone.
- **Known risks:**
  - First-sighting dates also reflect when people start looking and posting, and reporting may rise with the site's traffic. Use a robust onset (e.g. the 10th percentile of report dates per area and year, with a minimum report count) rather than the single earliest report.
  - Zip and town pins cluster on population centres. Compare at a coarse scale (e.g. by Level III ecoregion, or a grid of about 50 km) and by latitude band, not point by point.
  - **Permission.** The Terms and Conditions (https://www.thegreatmorel.com/terms/) grant only a personal-use licence to the site, "not to download (other than page caching) or modify it ... except with express written consent", and exclude "any derivative use" and "any use of data mining, robots, or similar data gathering and extraction tools". They also claim copyright in "data compilations". The map's KML, GeoJSON and GeoRSS export buttons do not override this. So: ask the owner in writing, describe the use (non-commercial research, only derived onset dates kept, attribution), and do not download until they say yes. Keep their reply with the project records.
  - **Shrinking archive.** The site says that from 2027 it will keep only the last two years of historical maps, and that GPS coordinates for older years are available on request. Maps for 2017–2024 are online now. Asking soon may matter, and the request could also cover the older years.
  - Coverage before 2020 may be thin or in a different map format.
- **Evidence:** Checked on the site on 2026-12-20. Submissions take zip code, city, state and date found, with optional county, conditions and up to two images; markers are placed by zip or town, not GPS; the season map offers KML, GeoJSON and GeoRSS export; the historical maps page lists seasons 2017–2026; the terms are quoted above. Sources: https://www.thegreatmorel.com/morel-sightings/, https://www.thegreatmorel.com/2023-sightings-map/, https://www.thegreatmorel.com/historical-maps/, https://www.thegreatmorel.com/terms/
