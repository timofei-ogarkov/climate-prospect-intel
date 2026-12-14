# Manual spot check (acceptance step)

The acceptance criteria ask for 10 random facts to be checked against their URLs by hand.
The sample below is fixed (`python src/sample_facts.py 10 42`), so a reviewer checks the same
rows. Open each URL, find the claim, and fill in the last two columns.

Not done yet: this table must be filled in by a person, not by the build.

| fact_id | company | field | value | matches source? (yes/no) | note |
|---|---|---|---|---|---|
| F192 | Kuehne+Nagel | net_zero_scope | value_chain |  |  |
| F035 | Continental | progress_pct | 74.8 |  |  |
| F009 | BMW Group | interim_target | -40 Mt CO2e by 2030 and -60 Mt CO2e by 2035 vs 2019 |  |  |
| F085 | Merck KGaA | ghg_data_year | 2025 |  |  |
| F075 | Novartis | net_zero_scope | value_chain |  |  |
| F070 | Novartis | scope12_t | 214000 |  |  |
| F044 | Schaeffler | net_zero_target | 2050 |  |  |
| F033 | Continental | interim_target | Tire production 0.17 t CO2e/t by 2030; 0.13 by 2035 (intensity) |  |  |
| F164 | Nestle | net_zero_target | 2050 |  |  |
| F029 | Continental | scope12_t | 707000 |  |  |
