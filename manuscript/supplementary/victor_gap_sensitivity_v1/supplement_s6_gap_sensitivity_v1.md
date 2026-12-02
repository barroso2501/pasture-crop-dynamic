# Supplement S6 — Sensitivity of observed pasture re-entry to missing labels and short interruptions

**Version:** 1.0 · **Incorporated:** 2 December 2026. Original contribution: Victor (GitHub: VictorGit10), [source snapshot](https://github.com/VictorGit10/testes-pasture-crop-dynamic/tree/a296f696536cb14525262178a26ebc77f2be9fe3). Tables S6a–S6e and Figure S6 are provisional supplementary labels. This external sensitivity population is separate from the canonical 24,889-cell accounting domain.

## Population, rules and assurance

The contributor processed MapBiomas Collection 11 coverage v3 annual labels, 1985–2025, on the native geographic lattice within the IBGE/geobr 2019 Cerrado polygon. Areas were calculated by raster row using the documented authalic-sphere pixel-area formula. The seven selected endpoint-conversion populations comprise PAS at t0 and TMP at t0+5 for t0 = 1985, 1990, …, 2015. Their **original summed interval area of 13,647,624.566 ha** is the fixed pooled denominator. Original endpoint labels, conversion membership and pixel-area weights are retained across sensitivity rules. A pixel can contribute in multiple intervals; summed interval area is not unique converted land. There is no extrapolation to the Amazon or to the canonical whole-cell biome totals.

The original annual-label engine classifies the current PAS spell at t0. It identifies confirmed re-entry when the spell follows a valid non-PAS observation and PAS was observed strictly earlier. A missing label immediately before the return yields unresolved current-spell origin. Missing means code 0, code 27 or an unrecognized coverage code under the supplied lookup. A valid published label is not proof of independent annual image support or thematic correctness.

For each original re-entry, the interruption comprises all years strictly between the last PAS observation before that interruption and the start of the PAS spell in progress at t0. We retain the original interruption group and length (1, 2, 3–4, or ≥5 years). Groups distinguish a valid non-PAS label in every intervening year from at least one missing label within the interruption. Returns immediately following a missing label are reported separately as unresolved; they are not added to the re-entry numerator.

The supplied engine is run without smoothing (r0), with valid one-year non-PAS interruptions bounded by PAS filled as PAS (r1), and with valid interruptions of up to two years filled (r2). Missing labels are never filled. The modified annual history is used only to reconstruct spell attribution. Original PAS→TMP endpoint populations and their denominators remain fixed. The contributor's implementation applies the one-year pass first, followed by the two-year pass for r2, using the full annual series available to it. These are retrospective label-sensitivity scenarios, not corrected maps or estimates of the classification-error rate.

Each original re-entry contribution is followed into its new state. If filling joins the current spell to an earlier spell that was itself a re-entry, it remains re-entry but is marked as an earlier re-entry. It can instead become initial, first observed entry, confirmed entry with uncertain earlier history, or unresolved. Partition checks preserve the original area within each interval/group/length combination.

## Table S6a. Pooled sensitivity with fixed original endpoint denominator

| Rule | Re-entry interval area (ha) | % of original PAS→TMP | % of original re-entry retained |
|---|---|---|---|
| Original | 1,118,466.467 | 8.195 | 100.0 |
| Fill valid 1-year breaks | 1,079,026.213 | 7.906 | 96.5 |
| Fill valid breaks of ≤2 years | 923,045.341 | 6.763 | 82.5 |

These are ratios of summed areas, not averages of interval percentages or exposure-adjusted hazards. Re-entry occupies 8.195% of original conversion under r0 and 6.763% under r2; 82.528% of the original re-entry area retains that label under r2.

## Table S6b. Published-label completeness of the original interruption

| Interruption group in original rule | Interval area (ha) | Episode classification |
|---|---|---|
| Valid class in every intervening year | 1,118,465.943 | yes |
| Missing class within interruption | 0.524 | yes |
| Missing class immediately before return | 1.645 | no_unresolved_current_spell |

Internal gaps contribute 0.524 ha, all in the ≥5-year category. The 1.645 ha immediately following a gap are already excluded from re-entry by the original engine. These are summed interval areas and should not be reported as a count of unique pixels. A zero internal-gap count in the one-year category follows the episode definition: a one-year missing interruption is adjacent to the return and therefore unresolved.

## Table S6c. Sensitivity within each interval

| Interval | Original PAS→TMP (ha) | Original re-entry (%) | Fill 1 year (%) | Fill ≤2 years (%) | Retained after ≤2 years (%) |
|---|---|---|---|---|---|
| 1985-1990 | 1,186,259.756 | 0.000 | 0.000 | 0.000 | undefined |
| 1990-1995 | 1,354,945.742 | 0.668 | 0.508 | 0.158 | 23.7 |
| 1995-2000 | 1,501,323.508 | 4.466 | 4.180 | 3.278 | 73.4 |
| 2000-2005 | 2,615,179.640 | 6.942 | 6.675 | 5.647 | 81.3 |
| 2005-2010 | 1,819,769.420 | 11.229 | 10.827 | 9.257 | 82.4 |
| 2010-2015 | 2,889,787.627 | 11.518 | 11.174 | 9.606 | 83.4 |
| 2015-2020 | 2,280,358.873 | 14.191 | 13.809 | 12.189 | 85.9 |

The first interval has no re-entry by construction. Re-entry retention after filling up to two years is 23.7% in 1990–1995 and 85.9% in 2015–2020. Earlier intervals have less observation time in which to accumulate returns and long interruptions. Neither the increasing share nor the retention contrast isolates a temporal change in management or an alternation-rate trend.

## Table S6d. Destination of the original re-entry area under modified rules

| State assigned to original re-entry area | Fill 1 year (ha) | Fill ≤2 years (ha) |
|---|---|---|
| Re-entry, same current-spell start | 1,070,941.915 | 904,619.022 |
| Re-entry after joining an earlier re-entry spell | 8,084.298 | 18,426.319 |
| Initial continuous spell under the modified rule | 20,644.359 | 115,655.369 |
| First observed entry | 18,795.195 | 79,763.486 |
| Confirmed entry with uncertain earlier history | 0.611 | 1.747 |
| Unresolved current spell | 0.088 | 0.524 |

Under r2, approximately 18,426 ha retain re-entry after joining an earlier re-entry spell. Therefore nonzero residuals among the originally short interruptions are compatible with correct smoothing: their current spell begins earlier, following a different, older interruption. The groups and lengths in Table S6e remain those of r0.

## Table S6e. Original interruption lengths and retained area

| Original interruption group | Original duration | Original re-entry (ha) | Retained: fill 1 year (ha) | Retained: fill ≤2 years (ha) |
|---|---|---|---|---|
| valid_class_each_year | 1ano | 47,524.552 | 8,084.298 | 6,299.714 |
| valid_class_each_year | 2anos | 166,322.893 | 166,322.893 | 12,126.605 |
| valid_class_each_year | 3-4anos | 296,166.623 | 296,166.623 | 296,166.623 |
| valid_class_each_year | 5+anos | 608,451.875 | 608,451.875 | 608,451.875 |
| gap_within_interruption | 1ano | 0.000 | 0.000 | 0.000 |
| gap_within_interruption | 2anos | 0.000 | 0.000 | 0.000 |
| gap_within_interruption | 3-4anos | 0.000 | 0.000 | 0.000 |
| gap_within_interruption | 5+anos | 0.524 | 0.524 | 0.524 |

Approximately 80.880% of original re-entry area has interruption lengths of at least three years. These lengths are outside the modified rules; their unchanged contribution is a design property, not an independent demonstration of classification accuracy or long-sequence robustness. Filling only short interruptions also cannot rule out persistent multi-year confusion between mapped classes.

## Figure S6

![Gap and short-interruption sensitivity](../../../figures/victor_gap_sensitivity_v1/fig_s6_victor_gap_sensitivity_v1.png)

Panel a shows retained re-entry contribution to the fixed original pooled PAS→TMP denominator, colored by **original** interruption length. Panel b uses the original PAS→TMP denominator of each interval. Lengths and groups are not redefined after smoothing. The first-interval zero is definitional, and early-history censoring limits temporal interpretation. The [full caption](../../../figures/victor_gap_sensitivity_v1/fig_s6_victor_gap_sensitivity_v1_caption.md) records population and source details.

## Verification and interpretation boundary

The incorporation authenticates 15 source files at the contributor's fixed commit, audits 1,081 table rows, reproduces all three original summary tables, and compares interval numerators and denominators with the earlier contributor table. Maximum rounding residuals are 0.001 ha within partitions and 0.002 ha against that earlier table. Thirteen supplied synthetic histories pass a local NumPy execution of the exact original analytical functions with raster imports and I/O omitted. This review did not rerun Earth Engine or the full Cerrado raster processing, authenticate the original tile inventory, or estimate thematic accuracy. Source tables and the original Portuguese figure are archived unchanged.

The supported conclusion is that **most area originally attributed to re-entry remains attributed to re-entry after filling valid interruptions of up to two years, while explicit internal missing labels contribute negligibly within this published-map population**. It does not demonstrate that every mapped return is a real land-use change, identify crop–livestock rotation, or quantify alternation across all pasture and cropland pixels. Attribution remains conditional on endpoint conversion, the observation window and the chosen support. Canonical matrix v4.4 and events-v6 are unchanged.
