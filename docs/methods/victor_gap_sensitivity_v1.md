# Method — attributed Cerrado gap sensitivity v1

**2 December 2026.** This specification incorporates the supplied computation without modifying the canonical origin engine or raster accounting.

## Estimand

The numerator is area of original PAS(t0)→TMP(t0+5) interval contributions whose current observed pasture spell at t0 is attributed to re-entry under each rule. The pooled denominator is the sum of original endpoint-conversion areas over seven quinquennia ending by 2020. Period-specific denominators are their corresponding original endpoint areas. Numerator reclassification never changes the selected endpoint population. Original group and duration labels are retained for tracking the same contributions across scenarios.

## Source support and code

The contributor's pixel mask is the Cerrado IBGE/geobr 2019 polygon, on coverage-v3's native lattice, with 41 annual bands. It differs from the canonical complete-cell support and its primary-biome attribution. Class grouping and the current-spell recurrence are supplied Python implementations; this review does not claim a new exhaustive equivalence test against the GEE graph. Exact code, source hashes, repository and commit are in the [source manifest](../../config/victor_gap_sensitivity_v1/source_manifest_v1.json).

Missing class means group NONE/NOD: masked/unclassified code 0, code 27, or a code outside the supplied class lists. Histories with a valid label every year are complete **in the published classification**, not independently validated yearly observations. The contributor reports that only code 0 is present in these missing-label groups; upstream gap filling may itself supply valid published labels.

## Interruption and scenarios

Count years strictly between last PAS before interruption and the beginning of the current PAS spell at t0. Missing labels within the interruption form the internal-gap group if the return follows a valid non-PAS year. A return immediately after a missing year has unresolved current-spell origin and is tabulated separately. Earlier PAS establishes observed re-entry; first ever establishment is not inferred.

r0 keeps the supplied annual history. r1 fills valid 1-year non-PAS stretches bounded by PAS. r2 applies the one-year pass then fills valid 2-year stretches bounded by PAS. Missing labels remain missing. All original annual classes, including confidence-valid nonagricultural classes, are subject to this deliberately broad sensitivity rule. It is not a proposed correction to the coverage product. The procedure uses the contributor's full 1985–2025 annual series retrospectively; endpoint selection remains the original seven primary-interval populations.

For original re-entry area, keep separate: same-spell re-entry, re-entry after joining an older re-entry spell, initial under the modified rule, first observed entry, uncertain prior history and unresolved current spell. Reclassifying the first observed entry is not evidence of an earlier physical establishment date. Durations of at least 3 years lie outside these rules and remain unchanged by design.

## Reproduction and assurance

From repository root:

```bash
python analysis/22a_review_victor_gap_sensitivity_v1.py --synthetic
python analysis/22b_plot_victor_gap_sensitivity_v1.py
python analysis/22c_validate_victor_gap_incorporation_v1.py
```

The standard-library numerical audit checks SHA-256, positive original denominators, finite/nonnegative values, unique keys, seven intervals, composition and same-contribution closure, preservation of original comparison values, and row-wise reproduction of the contributor's three summaries. Zero-denominator fractions remain blank in new derivative CSVs; original contributor `nan` fields are preserved in the source archive. NumPy is required for the 13 supplied synthetic cases; exact source AST functions are executed with raster imports and I/O omitted. Matplotlib renders the English figure. Full raster execution still requires the contributor's tile and geometry inputs and geospatial dependencies; those bytes are not part of this compact incorporation.

Results and interpretation are in the [English supplement](../../manuscript/supplementary/victor_gap_sensitivity_v1/supplement_s6_gap_sensitivity_v1.md).
