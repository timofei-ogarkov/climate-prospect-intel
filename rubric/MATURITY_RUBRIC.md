# Climate maturity rubric

Five criteria, each scored 0-3. Every score is computed by `src/scoring.py`
from the facts in `sources/SOURCES.csv`, so a second person applying this
rubric to the same facts gets the same numbers. A criterion that cannot be
scored from the sources reviewed is marked **n/d** ("not determined").
**n/d is not 0**: 0 means the company is known not to do the thing; n/d means
we did not find evidence either way.

Scores describe what the company *publishes*, not how good its climate
performance is. They are a lower bound: evidence on pages we did not read
does not count until it is added to `SOURCES.csv`.

## C1. GHG disclosure (Scope 1, 2, 3)

Fields used: `scope12_t` (or `scope1_t` + `scope2_mb_t`), `scope3_coverage`.

| Score | Threshold |
|------:|-----------|
| 3 | Scope 1+2 value for the group is published **and** Scope 3 is published as a total (all categories, or all categories the company assesses as significant): `scope3_coverage = full` |
| 2 | Scope 1+2 value published **and** Scope 3 only partly: selected categories or an intensity figure (`scope3_coverage = partial`) |
| 1 | Scope 1+2 value published, no Scope 3 figure |
| 0 | Company states it does not publish a GHG inventory (`scope12_t = none`) |
| n/d | No group-level Scope 1+2 value located |

## C2. Targets: ambition and validation

Fields used: `net_zero_target`, `net_zero_scope`, `sbti_status`,
`interim_target`, `climate_ambition`.

| Score | Threshold |
|------:|-----------|
| 3 | Time-bound net-zero / climate-neutral target covering the value chain (Scope 1-3, `net_zero_scope = value_chain`) **and** a near-term target the company states is validated by the SBTi (`sbti_status = validated`) |
| 2 | Exactly one of the two conditions for 3 |
| 1 | Some target or ambition is published (`interim_target`, an operations-only net-zero, or a `climate_ambition` without a year), but neither condition for 3 holds |
| 0 | Company states it has no climate target (`interim_target = none`) |
| n/d | No target information located |

"Validated" follows the company's own statement. A target that SBTi
validated in the past but that the company has since changed without
revalidation counts as `not_validated`.

## C3. Progress against the company's own baseline

Field used: `progress_pct` (reduction in %, positive = emissions went down).
Preferred basis is Scope 1+2 against the company's base year. If the company
only reports progress on a headline target (e.g. Scope 1-3 or net emissions),
that figure is used and the basis is shown in the tracker (`progress_basis`).
Where the company gives two numbers, the base and latest year are used to
calculate the percentage and the claim says "calculated".

| Score | Threshold |
|------:|-----------|
| 3 | Reduction of 50% or more |
| 2 | Reduction of at least 25% and below 50% |
| 1 | Reduction of at least 0% and below 25% |
| 0 | Emissions above the baseline (negative `progress_pct`) |
| n/d | No progress figure located, or the base year is the latest year (just reset) |

## C4. Renewable electricity share

Field used: `renewable_share_pct`. Basis is the company's own definition
(purchased electricity, site electricity, or, where only that is reported,
total energy); the claim in `SOURCES.csv` states which.

| Score | Threshold |
|------:|-----------|
| 3 | 90% or more |
| 2 | At least 50% and below 90% |
| 1 | Above 0% and below 50% |
| 0 | 0% (company states no renewable electricity) |
| n/d | No share located (a qualitative claim such as "carbon-free supply" is not a share) |

## C5. Implementation levers in place

Fields used: `lever_ppa`, `lever_onsite`, `lever_efficiency`. Score = number
of lever types with evidence (in place, or a quantified target):

1. **PPA**: a power purchase agreement (physical or virtual) is in place.
   A PPA mentioned only as a future option does not count.
2. **On-site generation**: on-site renewable generation exists, or has a
   quantified capacity / share target.
3. **Energy efficiency programme**: a named programme, management system
   (e.g. ISO 50001), concrete measures, or a quantified savings target.

| Score | Threshold |
|------:|-----------|
| 3 | All three lever types evidenced |
| 2 | Two |
| 1 | One |
| n/d | None located (0 is not used: absence of evidence is not evidence of absence) |

## Maturity index

`maturity_index = 100 * sum(scored criteria) / (3 * number of scored criteria)`,
rounded to a whole number. n/d criteria are left out of both the numerator
and the denominator, and the tracker shows how many criteria were scored
(`coverage`, e.g. 4/5). A company with two or more n/d criteria is flagged
**low confidence**.

## Prospect priority (who to call first)

Maturity says how well a company reports. A sales team also wants to know
where a company has committed to something it has not yet delivered: that is
where help with energy efficiency, decarbonisation advisory or PPAs is most
relevant. The priority score combines the two:

```
priority = 2 * C2  +  gap(C3)  +  gap(C4)  +  gap(C5)
gap(score) = 3 - score,   gap(n/d) = 1.5 (neutral midpoint)
```

- `2 * C2` (0-6): a validated, value-chain commitment means a budget and a
  deadline exist.
- gaps (0-9): the further the company is from 50%+ reduction, 90%+ renewable
  electricity and a full set of levers, the more work is left to do.
- n/d counts as the neutral midpoint 1.5: an unknown is neither a gap nor
  evidence of delivery. `tests/test_priority.py` shows how the top 5 changes if
  n/d is treated as 0 or 3 instead.

Ties are broken by the higher maturity index (better data makes a discovery
call easier), then alphabetically.

**Eligibility for the top 5:** at least 4 of 5 criteria scored (coverage
4/5 or 5/5). A low-confidence company can still rank high on priority, but
mostly because of unknowns; it goes on a *research-first* watch list instead
of the call list.

## Worked example (recalculate by hand)

**Henkel** (facts F-rows for Henkel in `SOURCES.csv`):
- C1: Scope 1+2 = 392,674 t, Scope 3 total reported (`full`) -> **3**
- C2: net zero 2045 covering Scope 1-3 and SBTi-validated targets -> **3**
- C3: Scope 1+2 -49.5% vs 2021 -> at least 25 and below 50 -> **2**
- C4: 97% renewable electricity -> **3**
- C5: PPA + on-site solar (Krusevac) + efficiency programme -> **3**
- Maturity index = 100 * 14 / 15 = **93**; coverage 5/5
- Priority = 2*3 + (3-2) + (3-3) + (3-3) = **7.0**

**DHL Group**:
- C1: Scope 1 6.46 Mt + Scope 2 0.06 Mt, Scope 3 total -> **3**
- C2: net zero 2050 + SBTi-verified 2030 sub-targets -> **3**
- C3: Scope 1+2 -13.3% vs 2021 -> **1**
- C4: 96.9% -> **3**
- C5: PPA only located -> **1**
- Maturity index = 100 * 11 / 15 = **73**; priority = 6 + 2 + 0 + 2 = **10.0**
