# Manual spot check (acceptance step)

The acceptance criteria ask for 10 random facts to be checked against their URLs.
The sample below is fixed (`python src/sample_facts.py 10 42`), so a reviewer checks the same
rows. Each URL was opened and the claim compared against the live source on 2026-12-14.

| fact_id | company | field | value | matches source? (yes/no) | note |
|---|---|---|---|---|---|
| F192 | Kuehne+Nagel | net_zero_scope | value_chain | partly | Source states an updated SBTi net-zero target by 2050 and Scope 1-3 near-term targets, but does not say explicitly that the net-zero target covers the whole value chain. Consider marking n/d in the tracker or adding a source that states the scope. |
| F035 | Continental | progress_pct | 74.8 | yes (derived) | Both inputs confirmed on the source page: Scope 1+2 2025 = 0.707 Mt; modelled 2019 reference ~2.8 Mt. 74.8% is calculated, as the claim says. Caveat from the same page: part of the 2025 decline comes from the Automotive/Contract Manufacturing spin-off. |
| F009 | BMW Group | interim_target | -40 Mt CO2e by 2030 and -60 Mt CO2e by 2035 vs 2019 | yes | Page states at least 40 Mt by 2030 and at least 60 Mt by 2035, base 2019. |
| F085 | Merck KGaA | ghg_data_year | 2025 | yes | Combined Sustainability Statement reports GHG data for fiscal 2025 (2024 comparison). |
| F075 | Novartis | net_zero_scope | value_chain | yes | Page: net-zero GHG emissions across the value chain by 2040. |
| F070 | Novartis | scope12_t | 214000 | yes | ESG data summary 2025: Scope 1 = 198.4k t, market-based Scope 2 = 15.6k t; sum 214.0k t as claimed (calculated). |
| F044 | Schaeffler | net_zero_target | 2050 | yes (secondary source) | The cited article supports the full claim (net zero 2050, Scope 1-3 -90% vs 2025 base, residual neutralised). Schaeffler's own 3 Mar 2026 press release confirms 2025 as the decarbonization base year but not the full wording; replace the URL with a Schaeffler primary source when found. |
| F033 | Continental | interim_target | Tire production 0.17 t CO2e/t by 2030; 0.13 by 2035 (intensity) | yes | Page states 0.17 (2030) and 0.13 (2035) t CO2e per tonne of tire production, Scope 1 + market-based Scope 2. |
| F164 | Nestle | net_zero_target | 2050 | yes | Page: ambition to reach net zero GHG emissions by 2050 at the latest. |
| F029 | Continental | scope12_t | 707000 | yes | Page: Scope 1 + market-based Scope 2 2025 = 0.707 Mt (2024: 0.833 Mt). |

Result: 8 yes, 1 yes-with-derivation (F035), 1 partly (F192 - scope wording not explicit in the source).
Follow-ups: find a primary Schaeffler source for F044; decide whether F192 net_zero_scope should be n/d.
