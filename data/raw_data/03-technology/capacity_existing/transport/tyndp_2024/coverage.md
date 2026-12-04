# TYNDP 2024 hydrogen-backbone coverage

The source files are the final March 2026 release of ENTSOG's TYNDP 2024
Annex A (projects) and Annex C2 (hydrogen infrastructure capacities). The
model uses the cumulative directional capacity of the `Less-Advanced`
infrastructure level in 2040. Annex C2 already aggregates the underlying
projects by country pair, so individual project capacities are not summed a
second time.

Capacities below are the source values in GWh/day. The dataset class converts
them to GW by dividing by 24 and assigns them to construction year 2040.

## Included model edges

| Edge | GWh/day | Edge | GWh/day |
|---|---:|---|---:|
| AT-DE | 150 | AT-IT | 126 |
| AT-SI | 33 | AT-SK | 144 |
| BE-DE | 91.2 | BE-FR | 108 |
| BE-LU | 58 | BE-NL | 120 |
| BG-EL | 89.967 | BG-RO | 80 |
| CH-DE | 93 | CZ-DE | 288 |
| DE-AT | 150 | DE-BE | 91.2 |
| DE-CZ | 432 | DE-DK | 103.2 |
| DE-FR | 192.9 | DE-NL | 302.5 |
| DE-PL | 119.2 | DK-DE | 343.2 |
| EE-LV | 200 | EL-BG | 85.508 |
| ES-FR | 358 | ES-PT | 81 |
| FI-SE | 1216 | FR-BE | 108 |
| FR-DE | 209.5 | FR-ES | 358 |
| FR-LU | 41 | HR-SI | 60 |
| HU-RO | 76.8 | HU-SI | 30 |
| HU-SK | 100 | IT-AT | 168 |
| IT-CH | 88 | LT-LV | 100 |
| LT-PL | 200 | LU-BE | 58 |
| LU-FR | 41 | LV-EE | 100 |
| LV-LT | 200 | NL-BE | 120 |
| NL-DE | 280.8 | PL-DE | 119.2 |
| PL-LT | 100 | PT-ES | 81 |
| RO-BG | 80 | RO-HU | 100 |
| SE-FI | 1216 | SI-AT | 33 |
| SI-HR | 60 | SI-HU | 30 |
| SK-AT | 144 | SK-CZ | 144 |
| SK-HU | 100 |  |  |

## Documented links excluded from the current model

| Direction | GWh/day | Reason |
|---|---:|---|
| Algeria to Italy | 448 | Algeria is not a model node. |
| Bosnia and Herzegovina to Croatia | 115 | Bosnia and Herzegovina is not a model node. |
| Bulgaria to North Macedonia | 2.329 | North Macedonia is not a model node. |
| Croatia to Bosnia and Herzegovina | 115 | Bosnia and Herzegovina is not a model node. |
| Cyprus to Greece | 30 | Cyprus is not a model node. |
| Greece to Cyprus | 30 | Cyprus is not a model node. |
| Israel to Greece | 120 | Israel is not a model node. |
| Morocco to Spain | 106 | Morocco is not a model node. |
| Ukraine to Slovakia | 144 | Ukraine is not a model node. |
| Finland to Germany | 502 | The model energy system defines no FI-DE edge. |
| Finland to Poland | 810 | The model energy system defines no FI-PL edge. |
| Belgium to United Kingdom | 96 | Offshore chemical pipelines are disabled. |
| Estonia to Finland | 100 | Offshore chemical pipelines are disabled. |
| Finland to Estonia | 200 | Offshore chemical pipelines are disabled. |
| Greece to Italy | 150 | Offshore chemical pipelines are disabled. |
| Norway to Germany | 432 | Offshore chemical pipelines are disabled. |
| United Kingdom to Belgium | 96 | Offshore chemical pipelines are disabled. |

Zero-capacity country pairs and entries whose capacity is missing are also
excluded. If `allow_offshore_chemical_pipelines` is enabled, the six offshore
directions above are included automatically where the model edge exists.

These are planned, promoter-reported capacities. They must not be interpreted
as infrastructure existing today or as projects with guaranteed completion.
