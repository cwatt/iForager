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

- **Date:** 2026-12-13
- **Status:** proposed (Cassi is reading up)
- **Decision:** Use observations of related taxa (the "target group") as background points, rather than random points across the region.
- **Alternatives:**
  - Random background points across the region.
  - Random background with a bias layer (e.g. distance to roads) as a covariate or weight.
- **Rationale:** iNaturalist has no absences and is biased toward accessible places. Random background compares "places people go" with "everywhere", so the model partly learns access. Target-group background shares the same observer bias as the presences, so the difference between them is more likely to be habitat.
- **Evidence:** Phillips et al. (2009), *Ecological Applications*, on sample selection bias and target-group background. To revisit with this project's data.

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
- **Status:** accepted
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
