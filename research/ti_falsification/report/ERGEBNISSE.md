
# Ergebnisse der Falsifikationsstudie — alle Zahlen
Diese Datei wird vollständig aus den Dateien unter `results/` erzeugt (`python scripts/write_results_md.py`). Sie listet alle aggregierten Kennzahlen der Experimente A–F, der Kontrollen und der Datenprüfung. Die Einzelergebnisse (je Asset, Zeitebene, Statistik, Nullmodell, Horizont; 37.065 Zeilen) stehen in `results/result_matrix.csv` bzw. `.parquet`; der interpretierende Bericht ist `report/report.html`.

Zahlenformat: Dezimalkomma; „pp“ = Prozentpunkte; „bp“ = Basispunkte (1/10 000); „mbit“ = Millibit. Segmente: **Entwicklung** bis 2022-12-31, **Validierung** 2023–2024, **Holdout** 2025-01-01 bis 2026-11-30.


## 0. Kernergebnisse auf einen Blick

| Kennzahl | Wert |
|---|---|
| Zeitreihen | 15 (BTC, ETH, SOL × 5m, 15m, 1h, 4h, 1d) |
| Validierte Kerzen | 3.762.452 |
| Statistiken je Serie (Experiment A) | 156 + 10 Verteilungsabstände × 3 Maße |
| Fälle Serie × Statistik (Klassifikation A) | 2.340 |
| ADX > 25: Zeitanteil real / Gauß-RW (M0) / Permutation (M1) / GARCH (M3) | 49,5 % / 40,8 % / 50,8 % / 42,7 % |
| EMA20-„Support/Widerstand“ hält 5 Kerzen: real / M0 | 38,6 % / 39,0 % |
| RSI > 70 Zeitanteil: real / M0 | 4,6 % / 4,9 % |
| Klassifikation A: keine belastbare Abweichung | 308 |
| Klassifikation A: unzureichende Teststärke | 556 |
| Klassifikation A: nur gegenüber einfachen Nullmodellen | 204 |
| Klassifikation A: gegenüber einzelnen anspruchsvolleren | 1.193 |
| Klassifikation A: robust gegenüber allen anspruchsvolleren | 79 (5m: 71, 15m: 7, 1h: 1, 4h: 0, 1d: 0) |
| davon streng robust (BY + Holdout-Replikation) | 6 |
| Holdout-Replikation der in der Entwicklung BH-abgelehnten Tests (p<0,05, gleiches Vorzeichen) | 65,3 % (Basisrate bei nicht abgelehnten: 15,0 %) |
| D: Zusatznutzen in Walk-Forward UND Holdout — Rendite | 2 von 450 |
| D: … Richtung (Vorzeichen) | 73 von 450 |
| D: … absolute Rendite | 121 von 450 |
| D: … realisierte Volatilität | 192 von 450 |
| E: Holdout-Regeln mit BH-signifikantem Netto-Timing-Alpha (alle 3 Nullmodelle) | 0 von 105 |
| E: … nur roh (p<0,05 ohne Mehrfachtest-Korrektur) | 2 von 105: BTCUSDT 1d EMA_TREND, BTCUSDT 1d EMA_CROSS |


## 1. Daten und Datenqualität

| symbol | timeframe | n_raw_rows | n_bars | first_open | last_open | n_missing_bars | pct_missing | n_gaps | n_duplicate_rows | n_misaligned_timestamps | n_incomplete_or_after_cutoff | n_ohlc_inconsistent | n_nonpositive | n_zero_trade_bars_removed | n_return_outliers_flagged | n_flat_bars_H_eq_L | n_microsecond_timestamps_converted | rest_max_rel_dev |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 5m | 975.433 | 974.248 | 2017-08-17T04:00:00+00:00 | 2026-11-30T23:55:00+00:00 | 2.888 | 0,296 | 604 | 0 | 257 | 0 | 0 | 0 | 928 | 1.691 | 1.245 | 201.312 | 0 |
| BTCUSDT | 15m | 325.150 | 324.998 | 2017-08-17T04:00:00+00:00 | 2026-11-30T23:45:00+00:00 | 714 | 0,219 | 73 | 0 | 96 | 0 | 0 | 0 | 56 | 512 | 87 | 67.104 | 0 |
| BTCUSDT | 1h | 81.301 | 81.244 | 2017-08-17T04:00:00+00:00 | 2026-11-30T23:00:00+00:00 | 184 | 0,226 | 31 | 0 | 57 | 0 | 0 | 0 | 0 | 114 | 0 | 16.776 | 0 |
| BTCUSDT | 4h | 20.340 | 20.321 | 2017-08-17T04:00:00+00:00 | 2026-11-30T20:00:00+00:00 | 36 | 0,177 | 20 | 0 | 19 | 0 | 0 | 0 | 0 | 15 | 0 | 4.194 | 0 |
| BTCUSDT | 1d | 3.393 | 3.393 | 2017-08-17T00:00:00+00:00 | 2026-11-30T00:00:00+00:00 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 699 | 0 |
| ETHUSDT | 5m | 975.433 | 973.363 | 2017-08-17T04:00:00+00:00 | 2026-11-30T23:55:00+00:00 | 3.773 | 0,386 | 1.040 | 0 | 257 | 0 | 0 | 0 | 1.813 | 1.249 | 1.815 | 201.312 | 0 |
| ETHUSDT | 15m | 325.150 | 324.904 | 2017-08-17T04:00:00+00:00 | 2026-11-30T23:45:00+00:00 | 808 | 0,248 | 135 | 0 | 96 | 0 | 0 | 0 | 150 | 341 | 175 | 67.104 | 0 |
| ETHUSDT | 1h | 81.301 | 81.242 | 2017-08-17T04:00:00+00:00 | 2026-11-30T23:00:00+00:00 | 186 | 0,228 | 33 | 0 | 57 | 0 | 0 | 0 | 2 | 80 | 2 | 16.776 | 0 |
| ETHUSDT | 4h | 20.340 | 20.321 | 2017-08-17T04:00:00+00:00 | 2026-11-30T20:00:00+00:00 | 36 | 0,177 | 20 | 0 | 19 | 0 | 0 | 0 | 0 | 8 | 0 | 4.194 | 0 |
| ETHUSDT | 1d | 3.393 | 3.393 | 2017-08-17T00:00:00+00:00 | 2026-11-30T00:00:00+00:00 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 699 | 0 |
| SOLUSDT | 5m | 662.909 | 662.715 | 2020-08-11T06:00:00+00:00 | 2026-11-30T23:55:00+00:00 | 477 | 0,0719 | 151 | 0 | 6 | 0 | 0 | 0 | 188 | 569 | 327 | 201.312 | 0 |
| SOLUSDT | 15m | 220.971 | 220.955 | 2020-08-11T06:00:00+00:00 | 2026-11-30T23:45:00+00:00 | 109 | 0,0493 | 11 | 0 | 6 | 0 | 0 | 0 | 10 | 138 | 1 | 67.104 | 0 |
| SOLUSDT | 1h | 55.247 | 55.241 | 2020-08-11T06:00:00+00:00 | 2026-11-30T23:00:00+00:00 | 25 | 0,0452 | 11 | 0 | 6 | 0 | 0 | 0 | 0 | 31 | 0 | 16.776 | 0 |
| SOLUSDT | 4h | 13.817 | 13.811 | 2020-08-11T04:00:00+00:00 | 2026-11-30T20:00:00+00:00 | 6 | 0,0434 | 6 | 0 | 6 | 0 | 0 | 0 | 0 | 4 | 0 | 4.194 | 0 |
| SOLUSDT | 1d | 2.303 | 2.303 | 2020-08-11T00:00:00+00:00 | 2026-11-30T00:00:00+00:00 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 699 | 0 |

Größte Lücken und Ausreißer je Serie: `results/data_quality/data_quality.json`.


### Konsistenz 5m → gröbere Zeitebenen

| symbol | pair | n_compared | open_exact_share | open_max_rel_dev | high_exact_share | high_max_rel_dev | low_exact_share | low_max_rel_dev | close_exact_share | close_max_rel_dev |
|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 5m->15m | 324.392 | 1 | 0 | 0,9999969 | 0,0001788429 | 0,9999969 | 0,0004324342 | 1 | 0 |
| BTCUSDT | 5m->1h | 80.822 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |
| BTCUSDT | 5m->4h | 20.075 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |
| BTCUSDT | 5m->1d | 3.292 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |
| ETHUSDT | 5m->15m | 323.849 | 1 | 0 | 1 | 0 | 0,9999969 | 0,0004449597 | 1 | 0 |
| ETHUSDT | 5m->1h | 80.604 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |
| ETHUSDT | 5m->4h | 20.016 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |
| ETHUSDT | 5m->1d | 3.287 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |
| SOLUSDT | 5m->15m | 220.811 | 1 | 0 | 0,9999909 | 0,0004653568 | 0,9999955 | 0,0002091394 | 1 | 0 |
| SOLUSDT | 5m->1h | 55.115 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |
| SOLUSDT | 5m->4h | 13.713 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |
| SOLUSDT | 5m->1d | 2.247 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |


## 2. Nullmodelle

| Modell | Konstruktion |
|---|---|
| M0 | Gaussian random walk: iid N(mu, s^2) log returns (drift and volatility from training data) |
| M1 | Empirical shuffle: random permutation of training bars (returns with their intrabar shape) |
| M2_L10 | Circular block bootstrap of training bars, block length 10 |
| M2_L100 | Circular block bootstrap of training bars, block length 100 |
| M2_L500 | Circular block bootstrap of training bars, block length 500 |
| M3 | GARCH(1,1) with standardised Student-t innovations, constant mean |
| M4 | GJR-GARCH(1,1) with standardised Student-t innovations (leverage/asymmetry), constant mean |
| M5 | IAAFT surrogate of training returns (exact return distribution + approx. power spectrum) |


### Surrogat-Validierung: Anteil der 15 Serien, in denen die reale Eigenschaft im 95 %-Band der Surrogate liegt

| group | property | M0 | M1 | M2_L10 | M2_L100 | M2_L500 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|---|---|
| asymmetry (leverage) | leverage1 | 20,0 % | 20,0 % | 100,0 % | 100,0 % | 100,0 % | 66,7 % | 66,7 % | 26,7 % |
| asymmetry (leverage) | leverage_sum10 | 13,3 % | 13,3 % | 46,7 % | 100,0 % | 100,0 % | 73,3 % | 100,0 % | 20,0 % |
| intrabar range | acf_logrange1 | 0,0 % | 0,0 % | 6,7 % | 100,0 % | 100,0 % | 60,0 % | 60,0 % | 0,0 % |
| intrabar range | corr_range_absr | 6,7 % | 86,7 % | 100,0 % | 100,0 % | 100,0 % | 73,3 % | 66,7 % | 86,7 % |
| intrabar range | range_to_sd | 0,0 % | 86,7 % | 100,0 % | 100,0 % | 100,0 % | 46,7 % | 60,0 % | 86,7 % |
| intraday seasonality | seasonality | 0,0 % | 0,0 % | 0,0 % | 0,0 % | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| linear autocorrelation | acf_r1 | 0,0 % | 0,0 % | 100,0 % | 100,0 % | 100,0 % | 86,7 % | 86,7 % | 66,7 % |
| linear autocorrelation | acf_r2 | 20,0 % | 33,3 % | 100,0 % | 100,0 % | 100,0 % | 93,3 % | 93,3 % | 66,7 % |
| linear autocorrelation | acf_r5 | 66,7 % | 66,7 % | 93,3 % | 100,0 % | 100,0 % | 100,0 % | 100,0 % | 66,7 % |
| marginal distribution | ret_kurt | 0,0 % | 100,0 % | 100,0 % | 100,0 % | 100,0 % | 46,7 % | 53,3 % | 100,0 % |
| marginal distribution | ret_mean | 100,0 % | 100,0 % | 100,0 % | 100,0 % | 100,0 % | 100,0 % | 100,0 % | 100,0 % |
| marginal distribution | ret_sd | 100,0 % | 100,0 % | 100,0 % | 100,0 % | 100,0 % | 93,3 % | 93,3 % | 100,0 % |
| marginal distribution | ret_skew | 0,0 % | 100,0 % | 100,0 % | 100,0 % | 100,0 % | 100,0 % | 100,0 % | 100,0 % |
| price position in bar | close_pos_mean | 80,0 % | 46,7 % | 100,0 % | 100,0 % | 100,0 % | 93,3 % | 100,0 % | 60,0 % |
| variance ratio (trend/mean reversion) | vr10 | 33,3 % | 26,7 % | 86,7 % | 100,0 % | 100,0 % | 86,7 % | 93,3 % | 66,7 % |
| variance ratio (trend/mean reversion) | vr50 | 33,3 % | 33,3 % | 53,3 % | 100,0 % | 100,0 % | 93,3 % | 100,0 % | 93,3 % |
| volatility clustering | acf_abs1 | 0,0 % | 0,0 % | 46,7 % | 100,0 % | 100,0 % | 93,3 % | 86,7 % | 0,0 % |
| volatility clustering | acf_abs10 | 6,7 % | 6,7 % | 6,7 % | 66,7 % | 100,0 % | 46,7 % | 46,7 % | 6,7 % |
| volatility clustering | acf_abs100 | 26,7 % | 26,7 % | 26,7 % | 26,7 % | 53,3 % | 93,3 % | 93,3 % | 26,7 % |


### Reale Werte der validierten Eigenschaften (Median über 15 Serien)

| property | real |
|---|---|
| acf_abs1 | 0,299 |
| acf_abs10 | 0,218 |
| acf_abs100 | 0,13 |
| acf_logrange1 | 0,589 |
| acf_r1 | -0,047 |
| acf_r2 | -0,013 |
| acf_r5 | -0,0024 |
| close_pos_mean | 0,508 |
| corr_range_absr | 0,801 |
| leverage1 | -0,0484 |
| leverage_sum10 | -0,243 |
| range_to_sd | 1,32 |
| ret_kurt | 21,5 |
| ret_mean | 0,00316 |
| ret_sd | 0,0111 |
| ret_skew | 0,0124 |
| seasonality | 0,11 |
| vr10 | 0,904 |
| vr50 | 0,852 |


### GARCH-Kalibrierung (Entwicklungsdaten)

| asset | timeframe | model | n_train | mu | omega | alpha | gamma | beta | nu | persistence | converged |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 5m | M3 | 562.437 | 6,804e-06 | 1,564e-08 | 0,09054 | 0 | 0,9095 | 4,639 | 1 | ja |
| BTCUSDT | 5m | M4 | 562.437 | 4,104e-06 | 1,575e-08 | 0,07973 | 0,02181 | 0,9094 | 4,637 | 1 | nein |
| BTCUSDT | 15m | M3 | 187.727 | 2,214e-05 | 5,1e-08 | 0,08098 | 0 | 0,919 | 4,001 | 1 | ja |
| BTCUSDT | 15m | M4 | 187.727 | 1,783e-05 | 5,143e-08 | 0,06963 | 0,02287 | 0,9189 | 3,999 | 1 | ja |
| BTCUSDT | 1h | M3 | 46.925 | 7,551e-05 | 1,777e-07 | 0,0605 | 0 | 0,9395 | 3,257 | 1 | ja |
| BTCUSDT | 1h | M4 | 46.925 | 7,036e-05 | 1,804e-07 | 0,0517 | 0,01806 | 0,9393 | 3,254 | 1 | ja |
| BTCUSDT | 4h | M3 | 11.740 | 0,0002256 | 6,883e-07 | 0,05492 | 0 | 0,9451 | 3,131 | 1 | ja |
| BTCUSDT | 4h | M4 | 11.740 | 0,0002139 | 7,202e-07 | 0,04406 | 0,02146 | 0,9452 | 3,123 | 1 | ja |
| BTCUSDT | 1d | M3 | 1.962 | 0,0009071 | 1,795e-05 | 0,07692 | 0 | 0,9231 | 3,204 | 1 | ja |
| BTCUSDT | 1d | M4 | 1.962 | 0,0009447 | 1,57e-05 | 0,08165 | -0,01784 | 0,9273 | 3,227 | 1 | ja |
| ETHUSDT | 5m | M3 | 561.552 | 6,098e-06 | 3,806e-08 | 0,09677 | 0 | 0,9032 | 4,587 | 1 | ja |
| ETHUSDT | 5m | M4 | 561.552 | 1,12e-06 | 3,827e-08 | 0,08453 | 0,02452 | 0,9033 | 4,594 | 1 | nein |
| ETHUSDT | 15m | M3 | 187.633 | 1,994e-05 | 1,008e-07 | 0,07724 | 0 | 0,9228 | 4,115 | 1 | ja |
| ETHUSDT | 15m | M4 | 187.633 | 1,032e-05 | 1,014e-07 | 0,0637 | 0,02693 | 0,9228 | 4,122 | 1 | ja |
| ETHUSDT | 1h | M3 | 46.923 | 6,852e-05 | 5,037e-07 | 0,06975 | 0 | 0,9302 | 3,457 | 1 | ja |
| ETHUSDT | 1h | M4 | 46.923 | 5,091e-05 | 5,198e-07 | 0,05685 | 0,02753 | 0,9294 | 3,457 | 1 | ja |
| ETHUSDT | 4h | M3 | 11.740 | 0,0002506 | 5,056e-06 | 0,0939 | 0 | 0,9061 | 3,29 | 1 | ja |
| ETHUSDT | 4h | M4 | 11.740 | 0,0002167 | 5,3e-06 | 0,08172 | 0,0278 | 0,9044 | 3,284 | 1 | ja |
| ETHUSDT | 1d | M3 | 1.962 | 0,001296 | 0,0002135 | 0,1259 | 0 | 0,8232 | 3,482 | 0,9491 | ja |
| ETHUSDT | 1d | M4 | 1.962 | 0,001191 | 0,0002369 | 0,1128 | 0,03515 | 0,811 | 3,484 | 0,9414 | ja |
| SOLUSDT | 5m | M3 | 250.904 | 1,274e-06 | 8,388e-08 | 0,08062 | 0 | 0,9194 | 4,976 | 1 | ja |
| SOLUSDT | 5m | M4 | 250.904 | -2,478e-06 | 8,376e-08 | 0,07602 | 0,009135 | 0,9194 | 4,978 | 1 | ja |
| SOLUSDT | 15m | M3 | 83.684 | -1,46e-05 | 2,812e-07 | 0,08086 | 0 | 0,9191 | 4,767 | 1 | ja |
| SOLUSDT | 15m | M4 | 83.684 | -2,301e-05 | 2,798e-07 | 0,07529 | 0,01105 | 0,9192 | 4,776 | 1 | ja |
| SOLUSDT | 1h | M3 | 20.922 | -0,000117 | 9,992e-07 | 0,06781 | 0 | 0,9322 | 4,422 | 1 | ja |
| SOLUSDT | 1h | M4 | 20.922 | -0,0001384 | 9,845e-07 | 0,06138 | 0,01222 | 0,9325 | 4,439 | 1 | ja |
| SOLUSDT | 4h | M3 | 5.230 | -0,0003735 | 1,179e-05 | 0,1079 | 0 | 0,8921 | 4,439 | 1 | ja |
| SOLUSDT | 4h | M4 | 5.230 | -0,0004631 | 1,165e-05 | 0,09367 | 0,02805 | 0,8923 | 4,491 | 1 | ja |
| SOLUSDT | 1d | M3 | 872 | -0,0007498 | 0,000606 | 0,1704 | 0 | 0,7379 | 4,577 | 0,9083 | ja |
| SOLUSDT | 1d | M4 | 872 | -0,0006715 | 0,000554 | 0,171 | -0,01335 | 0,7514 | 4,589 | 0,9158 | ja |


## 3. Negative und positive Kontrollen

| Kontrolle | wahrer Prozess |
|---|---|
| NEG_IID | iid Gaussian returns: no dependence of any kind |
| NEG_GARCH | GARCH(1,1)-t: volatility clustering, no return predictability |
| POS_MOM | AR(1) phi=+0.05 + GARCH-t: linear momentum (return predictability at lag 1) |
| POS_MR | AR(1) phi=-0.05 + GARCH-t: linear mean reversion |
| POS_REGIME | hidden Markov drift +/-0.1 sigma per bar, expected regime length 200 bars: nonlinear persistent trends |


### Experiment A: Anteil BH-signifikanter Statistiken je Kontrolle und Nullmodell

| asset | M0 | M1 | M2_L10 | M2_L100 | M2_L500 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|---|
| CTRL_NEG_GARCH | 8,3 % | 12,2 % | 1,9 % | 0,0 % | 0,0 % | 0,0 % | 0,0 % | 12,2 % |
| CTRL_NEG_IID | 0,0 % | 0,0 % | 0,0 % | 0,0 % | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_POS_MOM | 12,8 % | 9,0 % | 2,6 % | 0,0 % | 0,0 % | 0,0 % | 2,6 % | 40,4 % |
| CTRL_POS_MR | 8,3 % | 14,7 % | 3,2 % | 0,0 % | 0,0 % | 0,6 % | 0,6 % | 19,2 % |
| CTRL_POS_REGIME | 26,3 % | 34,6 % | 10,9 % | 0,0 % | 0,0 % | 25,0 % | 25,0 % | 1,3 % |


### Experiment A: Anteil roher p < 0,05

| asset | M0 | M1 | M2_L10 | M2_L100 | M2_L500 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|---|
| CTRL_NEG_GARCH | 10,9 % | 19,9 % | 9,6 % | 0,0 % | 0,0 % | 0,6 % | 0,0 % | 20,5 % |
| CTRL_NEG_IID | 1,3 % | 1,9 % | 0,0 % | 0,0 % | 0,0 % | 1,3 % | 1,3 % | 1,3 % |
| CTRL_POS_MOM | 21,8 % | 13,5 % | 2,6 % | 0,0 % | 0,0 % | 10,9 % | 9,6 % | 52,6 % |
| CTRL_POS_MR | 18,6 % | 25,0 % | 9,6 % | 0,0 % | 0,0 % | 3,2 % | 5,1 % | 28,8 % |
| CTRL_POS_REGIME | 43,6 % | 48,7 % | 30,1 % | 1,9 % | 0,0 % | 41,7 % | 43,6 % | 4,5 % |


### Experiment B: Anteil BH-signifikanter MI (Indikatormerkmale) je Ziel

| asset | absret | ret | rv | sign |
|---|---|---|---|---|
| CTRL_NEG_GARCH | 18,8 % | 6,2 % | 30,0 % | 0,0 % |
| CTRL_NEG_IID | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_POS_MOM | 26,2 % | 10,0 % | 23,8 % | 0,0 % |
| CTRL_POS_MR | 35,0 % | 13,8 % | 55,0 % | 0,0 % |
| CTRL_POS_REGIME | 1,2 % | 43,8 % | 1,2 % | 48,8 % |


### Experiment B: Anteil BH-signifikanter bedingter MI (Verschiebungs-Nullmodell)

| asset | absret | ret | rv | sign |
|---|---|---|---|---|
| CTRL_NEG_GARCH | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_NEG_IID | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_POS_MOM | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_POS_MR | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_POS_REGIME | 0,0 % | 0,0 % | 0,0 % | 0,0 % |


### Experiment D: Anteil nützlicher Vergleiche (CW-q < 0,05 und ΔR² > 0) je Vergleichsbasis

| asset | restricted | absret | ret | rv | sign |
|---|---|---|---|---|---|
| CTRL_NEG_GARCH | B0 | 65,0 % | 0,0 % | 72,5 % | 0,0 % |
| CTRL_NEG_GARCH | BENCH | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_NEG_GARCH | RICH | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_NEG_IID | B0 | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_NEG_IID | BENCH | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_NEG_IID | RICH | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_POS_MOM | B0 | 57,5 % | 7,5 % | 70,0 % | 5,0 % |
| CTRL_POS_MOM | BENCH | 3,3 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_POS_MOM | RICH | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_POS_MR | B0 | 57,5 % | 2,5 % | 75,0 % | 2,5 % |
| CTRL_POS_MR | BENCH | 0,0 % | 0,0 % | 3,3 % | 0,0 % |
| CTRL_POS_MR | RICH | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_POS_REGIME | B0 | 0,0 % | 62,5 % | 0,0 % | 50,0 % |
| CTRL_POS_REGIME | BENCH | 0,0 % | 0,0 % | 0,0 % | 0,0 % |
| CTRL_POS_REGIME | RICH | 0,0 % | 0,0 % | 0,0 % | 0,0 % |


### Experiment E auf Kontrollen

| asset | rule | timing_alpha_ann | timing_alpha_ann_p_M1 | timing_alpha_ann_p_M3 | sharpe_gross | sharpe_net_base |
|---|---|---|---|---|---|---|
| CTRL_NEG_IID | EMA_TREND | -0,363 | 0,791 | 0,756 | -1,4 | -2,53 |
| CTRL_NEG_IID | EMA_CROSS | -0,219 | 0,697 | 0,652 | -1,18 | -1,59 |
| CTRL_NEG_IID | MACD | 0,201 | 0,269 | 0,299 | -0,575 | -2,2 |
| CTRL_NEG_IID | ADX_TREND | -0,453 | 0,905 | 0,925 | -1,68 | -2,75 |
| CTRL_NEG_IID | RSI_MR | 0,397 | 0,154 | 0,194 | -0,339 | -0,469 |
| CTRL_NEG_IID | BB_MR | 0,247 | 0,284 | 0,264 | -0,159 | -1,15 |
| CTRL_NEG_IID | BB_BREAKOUT | -0,233 | 0,726 | 0,672 | -1,13 | -2,18 |
| CTRL_NEG_GARCH | EMA_TREND | 0,394 | 0,159 | 0,159 | 0,759 | 0,0989 |
| CTRL_NEG_GARCH | EMA_CROSS | -0,331 | 0,761 | 0,756 | -0,293 | -0,678 |
| CTRL_NEG_GARCH | MACD | 0,0252 | 0,473 | 0,483 | 0,219 | -1,27 |
| CTRL_NEG_GARCH | ADX_TREND | -0,141 | 0,627 | 0,592 | -0,203 | -1,09 |
| CTRL_NEG_GARCH | RSI_MR | -0,303 | 0,791 | 0,811 | -0,259 | -0,384 |
| CTRL_NEG_GARCH | BB_MR | -0,104 | 0,652 | 0,607 | -0,0752 | -1,1 |
| CTRL_NEG_GARCH | BB_BREAKOUT | -0,137 | 0,567 | 0,592 | -0,131 | -1,14 |
| CTRL_POS_MOM | EMA_TREND | 0,651 | 0,0547 | 0,0398 | 1,41 | 0,595 |
| CTRL_POS_MOM | EMA_CROSS | 0,381 | 0,194 | 0,169 | 0,952 | 0,551 |
| CTRL_POS_MOM | MACD | 0,534 | 0,109 | 0,0796 | 1,14 | -0,432 |
| CTRL_POS_MOM | ADX_TREND | 0,202 | 0,303 | 0,229 | 0,656 | -0,286 |
| CTRL_POS_MOM | RSI_MR | -0,391 | 0,881 | 0,871 | -0,375 | -0,527 |
| CTRL_POS_MOM | BB_MR | -0,0654 | 0,542 | 0,567 | 0,0916 | -0,892 |
| CTRL_POS_MOM | BB_BREAKOUT | 0,433 | 0,0945 | 0,129 | 1,18 | 0,149 |
| CTRL_POS_MR | EMA_TREND | -0,932 | 0,995 | 0,985 | -2,23 | -3,26 |
| CTRL_POS_MR | EMA_CROSS | -0,683 | 0,925 | 0,935 | -1,82 | -2,24 |
| CTRL_POS_MR | MACD | 0,543 | 0,0945 | 0,119 | 0,0105 | -1,51 |
| CTRL_POS_MR | ADX_TREND | 0,182 | 0,274 | 0,333 | -0,0162 | -0,897 |
| CTRL_POS_MR | RSI_MR | 0,28 | 0,308 | 0,249 | -0,425 | -0,585 |
| CTRL_POS_MR | BB_MR | -0,362 | 0,851 | 0,891 | -1,25 | -2,15 |
| CTRL_POS_MR | BB_BREAKOUT | 0,226 | 0,249 | 0,269 | -0,0981 | -1,04 |
| CTRL_POS_REGIME | EMA_TREND | 1,61 | 0,00498 | 0,00498 | 1,56 | 0,84 |
| CTRL_POS_REGIME | EMA_CROSS | 1,46 | 0,00498 | 0,00498 | 1,12 | 0,773 |
| CTRL_POS_REGIME | MACD | 0,107 | 0,388 | 0,428 | -1,18 | -2,71 |
| CTRL_POS_REGIME | ADX_TREND | 0,855 | 0,00995 | 0,00498 | 1,08 | 0,128 |
| CTRL_POS_REGIME | RSI_MR | -1,85 | 1 | 1 | -4,05 | -4,15 |
| CTRL_POS_REGIME | BB_MR | -0,728 | 0,96 | 0,95 | -2,42 | -3,36 |
| CTRL_POS_REGIME | BB_BREAKOUT | 1,01 | 0,00498 | 0,00995 | 1,17 | 0,256 |


## 4. Experiment A — Existenz statistischer Strukturen

### Anteil BH-signifikanter Statistiken je Indikatorfamilie und Nullmodell — Entwicklung

| indicator | M0 | M1 | M2_L10 | M2_L100 | M2_L500 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|---|
| ADX | 60,8 % | 39,7 % | 33,3 % | 4,5 % | 0,0 % | 48,8 % | 48,5 % | 41,3 % |
| BB | 59,4 % | 53,6 % | 45,6 % | 22,5 % | 7,2 % | 50,6 % | 48,1 % | 53,3 % |
| EMA | 36,8 % | 42,3 % | 25,5 % | 8,7 % | 0,0 % | 26,8 % | 26,9 % | 43,2 % |
| MACD | 44,8 % | 43,0 % | 31,1 % | 15,2 % | 0,4 % | 18,1 % | 18,1 % | 43,3 % |
| RSI | 44,6 % | 60,2 % | 37,2 % | 5,1 % | 0,0 % | 36,0 % | 36,6 % | 56,2 % |


### Anteil BH-signifikanter Statistiken je Zeitebene und Nullmodell — Entwicklung

| timeframe | M0 | M1 | M2_L10 | M2_L100 | M2_L500 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|---|
| 5m | 78,2 % | 85,3 % | 78,4 % | 33,1 % | 4,1 % | 70,3 % | 69,0 % | 83,8 % |
| 15m | 64,3 % | 78,4 % | 59,2 % | 13,2 % | 1,7 % | 59,4 % | 58,3 % | 73,1 % |
| 1h | 48,1 % | 46,4 % | 22,0 % | 3,8 % | 0,0 % | 29,9 % | 30,8 % | 54,9 % |
| 4h | 32,1 % | 19,0 % | 4,3 % | 0,4 % | 0,0 % | 12,4 % | 12,6 % | 22,2 % |
| 1d | 10,9 % | 8,3 % | 0,9 % | 0,0 % | 0,0 % | 2,6 % | 2,6 % | 2,1 % |


### Anteil BY-signifikanter Statistiken je Zeitebene und Nullmodell — Entwicklung

| timeframe | M0 | M1 | M2_L10 | M2_L100 | M2_L500 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|---|
| 5m | 70,3 % | 81,0 % | 71,6 % | 26,5 % | 3,4 % | 63,7 % | 61,3 % | 78,2 % |
| 15m | 54,1 % | 70,5 % | 50,0 % | 7,9 % | 1,1 % | 46,8 % | 46,8 % | 66,2 % |
| 1h | 38,7 % | 38,2 % | 15,2 % | 2,8 % | 0,0 % | 19,7 % | 21,8 % | 44,4 % |
| 4h | 21,2 % | 9,0 % | 1,1 % | 0,0 % | 0,0 % | 3,2 % | 2,6 % | 12,8 % |
| 1d | 1,5 % | 0,4 % | 0,0 % | 0,0 % | 0,0 % | 0,0 % | 0,0 % | 0,2 % |


### Anteil BH-signifikanter Statistiken je Indikatorfamilie und Nullmodell — Holdout

| indicator | M0 | M1 | M2_L10 | M2_L100 | M2_L500 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|---|
| ADX | 42,4 % | 31,2 % | 25,3 % | 10,9 % | 12,0 % | 25,3 % | 25,9 % | 32,5 % |
| BB | 49,2 % | 42,8 % | 38,3 % | 23,6 % | 14,2 % | 39,7 % | 38,3 % | 40,8 % |
| EMA | 18,7 % | 30,2 % | 17,0 % | 7,7 % | 8,6 % | 19,4 % | 18,2 % | 24,2 % |
| MACD | 37,0 % | 35,2 % | 20,7 % | 13,7 % | 8,1 % | 11,9 % | 11,5 % | 28,1 % |
| RSI | 28,1 % | 47,7 % | 27,9 % | 10,9 % | 11,7 % | 29,3 % | 29,1 % | 39,8 % |


### Anteil BH-signifikanter Statistiken je Zeitebene und Nullmodell — Holdout

| timeframe | M0 | M1 | M2_L10 | M2_L100 | M2_L500 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|---|
| 5m | 62,0 % | 77,8 % | 70,3 % | 35,3 % | 25,4 % | 60,7 % | 58,5 % | 66,7 % |
| 15m | 45,9 % | 62,2 % | 38,9 % | 15,8 % | 14,3 % | 43,8 % | 43,2 % | 56,6 % |
| 1h | 30,8 % | 31,2 % | 10,7 % | 6,6 % | 5,3 % | 14,1 % | 14,1 % | 26,9 % |
| 4h | 11,3 % | 7,3 % | 0,9 % | 1,5 % | 2,6 % | 3,2 % | 2,8 % | 6,8 % |
| 1d | 6,4 % | 4,5 % | 1,1 % | 1,1 % | 5,3 % | 1,7 % | 1,7 % | 2,1 % |


### Anteil BY-signifikanter Statistiken je Zeitebene und Nullmodell — Holdout

| timeframe | M0 | M1 | M2_L10 | M2_L100 | M2_L500 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|---|
| 5m | 55,6 % | 74,4 % | 62,2 % | 25,2 % | 17,5 % | 50,9 % | 48,7 % | 58,3 % |
| 15m | 36,8 % | 56,4 % | 28,8 % | 9,8 % | 8,3 % | 34,8 % | 33,1 % | 48,5 % |
| 1h | 19,9 % | 25,2 % | 4,9 % | 2,4 % | 3,2 % | 6,4 % | 6,0 % | 18,2 % |
| 4h | 4,5 % | 3,6 % | 0,2 % | 0,0 % | 0,4 % | 0,4 % | 0,0 % | 3,6 % |
| 1d | 0,2 % | 0,0 % | 0,0 % | 0,2 % | 4,7 % | 0,0 % | 0,0 % | 0,0 % |


### Klassifikation je Indikatorfamilie

| Indikator | Keine belastbare Abweichung nachweisbar | Unzureichende statistische Teststärke | Abweichung nur gegenüber einfachen Nullmodellen | Abweichung gegenüber einzelnen anspruchsvolleren Nullmodellen | Robuste Abweichung gegenüber anspruchsvolleren Nullmodellen | streng robust (BY + Holdout) | Tests gesamt |
|---|---|---|---|---|---|---|---|
| ADX | 40 | 78 | 38 | 217 | 2 | 0 | 375 |
| BB | 43 | 55 | 26 | 230 | 6 | 2 | 360 |
| EMA | 126 | 238 | 77 | 356 | 43 | 1 | 840 |
| MACD | 54 | 61 | 26 | 126 | 3 | 0 | 270 |
| RSI | 45 | 124 | 37 | 264 | 25 | 3 | 495 |


### Klassifikation je Zeitebene

| timeframe | Unzureichende statistische Teststärke | Keine belastbare Abweichung nachweisbar | Abweichung nur gegenüber einfachen Nullmodellen | Abweichung gegenüber einzelnen anspruchsvolleren Nullmodellen | Robuste Abweichung gegenüber anspruchsvolleren Nullmodellen |
|---|---|---|---|---|---|
| 5m | 8 | 14 | 14 | 361 | 71 |
| 15m | 12 | 29 | 28 | 392 | 7 |
| 1h | 45 | 87 | 49 | 286 | 1 |
| 4h | 132 | 132 | 68 | 136 | 0 |
| 1d | 359 | 46 | 45 | 18 | 0 |


### Klassifikation je Asset und Zeitebene

| asset | timeframe | Unzureichende statistische Teststärke | Keine belastbare Abweichung nachweisbar | Abweichung nur gegenüber einfachen Nullmodellen | Abweichung gegenüber einzelnen anspruchsvolleren Nullmodellen | Robuste Abweichung gegenüber anspruchsvolleren Nullmodellen |
|---|---|---|---|---|---|---|
| BTCUSDT | 15m | 4 | 6 | 10 | 132 | 4 |
| BTCUSDT | 1d | 119 | 19 | 12 | 6 | 0 |
| BTCUSDT | 1h | 11 | 21 | 19 | 105 | 0 |
| BTCUSDT | 4h | 31 | 40 | 26 | 59 | 0 |
| BTCUSDT | 5m | 2 | 1 | 5 | 111 | 37 |
| ETHUSDT | 15m | 3 | 7 | 10 | 135 | 1 |
| ETHUSDT | 1d | 119 | 17 | 11 | 9 | 0 |
| ETHUSDT | 1h | 12 | 25 | 14 | 104 | 1 |
| ETHUSDT | 4h | 29 | 48 | 25 | 54 | 0 |
| ETHUSDT | 5m | 1 | 4 | 2 | 124 | 25 |
| SOLUSDT | 15m | 5 | 16 | 8 | 125 | 2 |
| SOLUSDT | 1d | 121 | 10 | 22 | 3 | 0 |
| SOLUSDT | 1h | 22 | 41 | 16 | 77 | 0 |
| SOLUSDT | 4h | 72 | 44 | 17 | 23 | 0 |
| SOLUSDT | 5m | 5 | 9 | 7 | 126 | 9 |


### Klassifikation je Statistiktyp

| kind | Unzureichende statistische Teststärke | Keine belastbare Abweichung nachweisbar | Abweichung nur gegenüber einfachen Nullmodellen | Abweichung gegenüber einzelnen anspruchsvolleren Nullmodellen | Robuste Abweichung gegenüber anspruchsvolleren Nullmodellen |
|---|---|---|---|---|---|
| autocorrelation | 51 | 86 | 7 | 162 | 9 |
| distribution_location | 38 | 15 | 20 | 135 | 2 |
| distribution_scale | 33 | 24 | 11 | 114 | 13 |
| distribution_shape | 48 | 31 | 13 | 99 | 4 |
| duration | 154 | 44 | 74 | 175 | 18 |
| entropy | 16 | 0 | 8 | 55 | 11 |
| event_frequency | 69 | 42 | 40 | 177 | 17 |
| signal_success | 66 | 5 | 7 | 42 | 0 |
| state_frequency | 32 | 29 | 12 | 119 | 3 |
| transition_probability | 49 | 32 | 12 | 115 | 2 |


### Alle robusten Fälle (gegen M2_L100, M3, M4, M5 abgelehnt, gleiches Vorzeichen)

| asset | timeframe | indicator | signal | kind | z_M0 | z_M1 | z_M3 | z_M5 | min_abs_z_advanced | rejected_models_by | holdout_replicated | strict_robust |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 5m | ADX | adx_skew | distribution_shape | 4,35 | 16,3 | 7,73 | 15,5 | 4,82 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | ADX | adx_skew | distribution_shape | 1,11 | 10,7 | 4,32 | 11 | 4,05 | M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | BB | bb_frac_above | state_frequency | -7,3 | -19,5 | -10,9 | -13,4 | 3,17 | M0,M1,M2_L10,M3,M4,M5 | ja | nein |
| BTCUSDT | 5m | BB | bb_pctb_sd | distribution_scale | -27,1 | -64,7 | -34,4 | -57,9 | 9,03 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | BB | bb_pctb_sd | distribution_scale | -15,5 | -46,3 | -24,4 | -44,4 | 7,18 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | ja | ja |
| SOLUSDT | 5m | BB | bb_pctb_sd | distribution_scale | -3,59 | -21,3 | -9,26 | -17,1 | 3,77 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | ja | ja |
| BTCUSDT | 5m | EMA | ema200_cross_rate | event_frequency | 2,9 | 25,9 | 10,1 | 16,2 | 5,22 | M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema200_cross_rate | event_frequency | -0,0463 | 19,8 | 7,01 | 12,3 | 4,59 | M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | ema200_dist_acf1 | autocorrelation | -20,8 | -24,6 | -9,9 | -11 | 4,15 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema200_dist_acf1 | autocorrelation | -14,9 | -19,4 | -3,42 | -7,12 | 3,33 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| SOLUSDT | 5m | EMA | ema200_dist_acf1 | autocorrelation | -8,2 | -9,65 | -3,13 | -5,28 | 2,82 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | ema200_dist_acf10 | autocorrelation | -8,57 | -11,6 | -4,75 | -4,1 | 3,75 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema200_dist_acf10 | autocorrelation | -7,11 | -10,5 | -2,01 | -4,13 | 2,01 | M0,M1,M2_L10,M3,M4,M5 | nein | nein |
| SOLUSDT | 5m | EMA | ema200_dist_acf10 | autocorrelation | -4,93 | -6,32 | -2,19 | -3,71 | 1,97 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| SOLUSDT | 5m | EMA | ema200_dist_acf50 | autocorrelation | -2,36 | -3,4 | -1,64 | -3,6 | 1,45 | M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | ema200_dist_sd | distribution_scale | -19,1 | -19,4 | -2,9 | -11,6 | 0,0953 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema200_dist_sd | distribution_scale | -15,6 | -16,9 | -0,258 | -8,92 | 0,12 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| SOLUSDT | 5m | EMA | ema200_dist_sd | distribution_scale | -8,48 | -8,32 | -0,335 | -5,34 | 0,101 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | ema200_slope_sd | distribution_scale | -19,1 | -19,4 | -6,9 | -11,5 | 0,659 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema200_slope_sd | distribution_scale | -15,5 | -16,9 | -1,38 | -8,91 | 0,829 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| SOLUSDT | 5m | EMA | ema200_slope_sd | distribution_scale | -8,4 | -8,23 | -1,55 | -5,02 | 0,664 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | ja | ja |
| BTCUSDT | 5m | EMA | ema200_spell_mean | duration | -2,78 | -18,1 | -8,69 | -13,3 | 4,8 | M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema200_spell_mean | duration | 0,0311 | -15 | -6,32 | -10,6 | 4,29 | M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | ema20_50_cross_rate | event_frequency | 6,25 | 12,9 | 8,23 | 4,98 | 4,35 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema20_50_cross_rate | event_frequency | 3,91 | 9,66 | 5,63 | 2,47 | 2,47 | M0,M1,M2_L10,M2_L100,M3,M4 | nein | nein |
| BTCUSDT | 5m | EMA | ema20_50_spell_mean | duration | -5,88 | -11,4 | -7,59 | -4,79 | 4,17 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema20_50_spell_mean | duration | -3,77 | -8,81 | -5,32 | -2,43 | 2,43 | M0,M1,M2_L10,M2_L100,M3,M4 | nein | nein |
| BTCUSDT | 5m | EMA | ema20_cross_rate | event_frequency | 20 | 77 | 30,2 | 58,9 | 3,78 | M0,M1,M2_L10,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema20_cross_rate | event_frequency | 11 | 60 | 22 | 47,6 | 3,58 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | ema20_spell_mean | duration | -18,2 | -55,4 | -26,2 | -46,8 | 3,72 | M0,M1,M2_L10,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema20_spell_mean | duration | -10,4 | -45,7 | -19,7 | -39,2 | 3,53 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | ema20_sr_touch_rate | event_frequency | 39,9 | 87,7 | 31,4 | 73,1 | 4,21 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema20_sr_touch_rate | event_frequency | 34,5 | 71,2 | 26,7 | 59,3 | 3,69 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | ema50_cross_rate | event_frequency | 13 | 54,4 | 22,5 | 40,1 | 5,87 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema50_cross_rate | event_frequency | 7,25 | 43,8 | 16,9 | 32,7 | 4,74 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | ema50_spell_mean | duration | -11,8 | -37,4 | -19,1 | -31,5 | 5,62 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema50_spell_mean | duration | -6,86 | -32,4 | -15 | -26,9 | 4,58 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | ema50_sr_touch_rate | event_frequency | 24,2 | 59,7 | 22,3 | 48,3 | 6,06 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | ema50_sr_touch_rate | event_frequency | 18 | 48 | 17,7 | 39 | 5,15 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | trend_align_entry_rate | event_frequency | 13,2 | 55,2 | 23,4 | 40,1 | 3,43 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | trend_align_spell_mean | duration | -17,7 | -43,6 | -24,7 | -41 | 6,36 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | EMA | trend_align_spell_mean | duration | -11,1 | -37,3 | -17,9 | -34,2 | 5,02 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| SOLUSDT | 5m | EMA | trend_align_spell_mean | duration | -2,95 | -18,1 | -7,18 | -16,3 | 2,7 | M1,M2_L10,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | EMA | trend_align_spell_p90 | duration | -22,7 | -17,1 | -14,6 | -10,9 | 10,9 | M0,M1,M5 | nein | nein |
| BTCUSDT | 5m | MACD | macd_hist_extreme_spell_mean | duration | 4,86 | -7,69 | -4,63 | -4,34 | 4,34 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | MACD | macd_hist_extreme_spell_mean | duration | 4,74 | -5,94 | -5,25 | -4,13 | 4,13 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | MACD | macd_hist_turn_rate | event_frequency | 4,46 | 80,5 | 20,7 | 66,4 | 3,11 | M0,M1,M2_L10,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_acf20 | autocorrelation | -11 | -15,9 | -11,9 | -5,28 | 4,15 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | RSI | rsi_acf20 | autocorrelation | -9,31 | -13,6 | -9,96 | -2,45 | 2,45 | M0,M1,M2_L10,M2_L100,M3,M4 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_entropy10 | entropy | -34,8 | -114 | -47,2 | -140 | 6,27 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | RSI | rsi_entropy10 | entropy | -20,8 | -88,8 | -33,6 | -121 | 5,3 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_entropy3 | entropy | -23,6 | -93,2 | -35,4 | -94,9 | 5,16 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | RSI | rsi_entropy3 | entropy | -13 | -74,1 | -24,8 | -79,8 | 4,08 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | ja | ja |
| BTCUSDT | 5m | RSI | rsi_entropy_rate10 | entropy | 9,49 | -28,3 | -10,9 | -33,4 | 5,39 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | ja | ja |
| ETHUSDT | 5m | RSI | rsi_entropy_rate10 | entropy | 13 | -26 | -8,23 | -29,9 | 4,11 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| SOLUSDT | 5m | RSI | rsi_entropy_rate10 | entropy | 7,11 | -17,4 | -5,74 | -19,9 | 3,26 | M0,M1,M2_L10,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_entropy_rate3 | entropy | -20,2 | -75,4 | -31,6 | -61,2 | 6,13 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | RSI | rsi_entropy_rate3 | entropy | -9,45 | -54,8 | -20,4 | -46,8 | 4,16 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | ja | ja |
| SOLUSDT | 5m | RSI | rsi_entropy_rate3 | entropy | -2,37 | -29,8 | -9,52 | -27 | 2,81 | M1,M2_L10,M3,M4,M5 | ja | nein |
| BTCUSDT | 5m | RSI | rsi_frac_high | state_frequency | -13,6 | -66,9 | -21,3 | -59,1 | 3,09 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_frac_low | state_frequency | -13,6 | -65 | -16,7 | -62,3 | 3,24 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_high_entry_rate | event_frequency | -12,1 | -47 | -18,5 | -38,7 | 3,47 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_kurt | distribution_shape | 69,1 | 97,7 | 62,3 | 90,2 | 3,05 | M0,M1,M2_L10,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | RSI | rsi_kurt | distribution_shape | 56,9 | 81,6 | 52,6 | 76,4 | 3,69 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_low_entry_rate | event_frequency | -8,94 | -42,5 | -11,7 | -34,5 | 2,95 | M0,M1,M2_L10,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_p_mid_high | transition_probability | -13,1 | -50,3 | -19,8 | -42 | 3,65 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_p_mid_low | transition_probability | -9,98 | -46 | -13,4 | -38,3 | 3,16 | M0,M1,M2_L10,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_q05 | distribution_location | 19,3 | 75,1 | 21,8 | 75,8 | 3,43 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_q95 | distribution_location | -18,2 | -74,6 | -27,1 | -69 | 3,34 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 5m | RSI | rsi_sd | distribution_scale | -32,3 | -96 | -43 | -122 | 6,04 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 5m | RSI | rsi_sd | distribution_scale | -19,9 | -77,4 | -31,5 | -107 | 5,1 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 15m | BB | bb_pctb_sd | distribution_scale | -10,3 | -31,7 | -16 | -22,9 | 4,84 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 15m | BB | bb_pctb_sd | distribution_scale | -6,94 | -23,9 | -12,5 | -17,1 | 3,66 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| SOLUSDT | 15m | EMA | ema200_spell_max | duration | -1,74 | -1,94 | -1,72 | -1,86 | 1,32 | M1,M4,M5 | nein | nein |
| BTCUSDT | 15m | EMA | ema50_spell_max | duration | -1,51 | -1,9 | -1,36 | -1,67 | 1,36 |  | nein | nein |
| SOLUSDT | 15m | EMA | ema50_spell_max | duration | -1,94 | -2,19 | -2,12 | -1,96 | 1,68 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| BTCUSDT | 15m | EMA | ema50_sr_touch_rate | event_frequency | 9,98 | 28,6 | 10,8 | 22 | 3,25 | M0,M1,M2_L10,M3,M4,M5 | nein | nein |
| BTCUSDT | 15m | RSI | rsi_entropy_rate10 | entropy | 5,6 | -15,8 | -8,66 | -20 | 3,53 | M0,M1,M2_L10,M2_L100,M3,M4,M5 | nein | nein |
| ETHUSDT | 1h | EMA | ema20_spell_max | duration | -1,89 | -2,3 | -1,17 | -2,38 | 1,17 | M0,M1,M2_L10,M4,M5 | nein | nein |


### Holdout-Replikation der in der Entwicklung BH-abgelehnten Tests je Zeitebene und Nullmodell

| timeframe | M0 | M1 | M2_L10 | M2_L100 | M2_L500 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|---|
| 5m | 75,7 % | 86,2 % | 83,4 % | 47,1 % | 47,4 % | 81,2 % | 80,8 % | 71,2 % |
| 15m | 66,4 % | 74,9 % | 64,6 % | 61,3 % | 0,0 % | 70,1 % | 68,9 % | 69,3 % |
| 1h | 63,1 % | 66,8 % | 41,7 % | 55,6 % | – | 49,3 % | 48,6 % | 49,0 % |
| 4h | 38,0 % | 30,3 % | 5,0 % | 50,0 % | – | 29,3 % | 28,8 % | 26,9 % |
| 1d | 21,6 % | 10,3 % | 0,0 % | – | – | 8,3 % | 8,3 % | 10,0 % |

Anzahl der zugrunde liegenden Ablehnungen:


| timeframe | M0 | M1 | M2_L10 | M2_L100 | M2_L500 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|---|
| 5m | 366 | 399 | 367 | 155 | 19 | 329 | 323 | 392 |
| 15m | 301 | 367 | 277 | 62 | 8 | 278 | 273 | 342 |
| 1h | 225 | 217 | 103 | 18 | 0 | 140 | 144 | 257 |
| 4h | 150 | 89 | 20 | 2 | 0 | 58 | 59 | 104 |
| 1d | 51 | 39 | 4 | 0 | 0 | 12 | 12 | 10 |

Vorzeichen-Übereinstimmung Entwicklung/Holdout unter den Ablehnungen: 89,6 %.


### Statistiken nach Konsistenz über die 15 Serien (Top 60)

| Indikator | Statistik | Typ | robust (von 15) | streng robust | nur einfache | keine/zu schwach | Median z M0 | Median z M3 | Median z M5 |
|---|---|---|---|---|---|---|---|---|---|
| BB | bb_pctb_sd | distribution_scale | 5 | 2 | 3 | 3 | 0,836 | -0,957 | -3,78 |
| RSI | rsi_entropy_rate10 | entropy | 4 | 1 | 1 | 2 | 5,16 | -2,23 | -5,41 |
| EMA | ema200_slope_sd | distribution_scale | 3 | 1 | 0 | 8 | -1,42 | -0,316 | -1,05 |
| RSI | rsi_entropy_rate3 | entropy | 3 | 1 | 2 | 3 | 1,65 | -0,772 | -5,05 |
| EMA | ema200_dist_acf1 | autocorrelation | 3 | 0 | 0 | 9 | -0,664 | -1,04 | -0,913 |
| EMA | ema200_dist_acf10 | autocorrelation | 3 | 0 | 2 | 7 | -0,013 | -0,525 | -2,07 |
| EMA | ema200_dist_sd | distribution_scale | 3 | 0 | 0 | 8 | -1,31 | -0,0558 | -1,36 |
| EMA | ema50_sr_touch_rate | event_frequency | 3 | 0 | 0 | 7 | -0,52 | -0,186 | 2,55 |
| EMA | trend_align_spell_mean | duration | 3 | 0 | 3 | 3 | 1,53 | -2,07 | -5,83 |
| RSI | rsi_entropy3 | entropy | 2 | 1 | 1 | 2 | -0,106 | -2,45 | -11,9 |
| ADX | adx_skew | distribution_shape | 2 | 0 | 4 | 4 | -1,85 | -0,656 | -0,42 |
| EMA | ema200_cross_rate | event_frequency | 2 | 0 | 6 | 5 | -2,45 | -0,959 | -0,427 |
| EMA | ema200_spell_mean | duration | 2 | 0 | 6 | 5 | 3,48 | 0,624 | 0,243 |
| EMA | ema20_50_cross_rate | event_frequency | 2 | 0 | 1 | 7 | -1,42 | -0,888 | -0,773 |
| EMA | ema20_50_spell_mean | duration | 2 | 0 | 1 | 7 | 1,59 | 0,769 | 0,654 |
| EMA | ema20_cross_rate | event_frequency | 2 | 0 | 2 | 3 | -1,4 | 2,53 | 7,32 |
| EMA | ema20_spell_mean | duration | 2 | 0 | 2 | 3 | 1,41 | -2,46 | -6,58 |
| EMA | ema20_sr_touch_rate | event_frequency | 2 | 0 | 0 | 6 | 5,94 | 4,53 | 10 |
| EMA | ema50_cross_rate | event_frequency | 2 | 0 | 3 | 4 | -1,7 | -0,0507 | 2,3 |
| EMA | ema50_spell_max | duration | 2 | 0 | 2 | 10 | -0,113 | -0,309 | -0,865 |
| EMA | ema50_spell_mean | duration | 2 | 0 | 3 | 4 | 1,97 | 0,0231 | -2,19 |
| MACD | macd_hist_extreme_spell_mean | duration | 2 | 0 | 0 | 7 | 2,12 | -0,786 | 0,0453 |
| RSI | rsi_acf20 | autocorrelation | 2 | 0 | 1 | 9 | 0,00493 | -0,0777 | -0,738 |
| RSI | rsi_entropy10 | entropy | 2 | 0 | 1 | 2 | -0,902 | -3,59 | -17,9 |
| RSI | rsi_kurt | distribution_shape | 2 | 0 | 0 | 4 | 8,26 | 7,79 | 13,4 |
| RSI | rsi_sd | distribution_scale | 2 | 0 | 1 | 2 | -0,706 | -3,35 | -17,1 |
| BB | bb_frac_above | state_frequency | 1 | 0 | 2 | 8 | -0,77 | -1,89 | -0,618 |
| EMA | ema200_dist_acf50 | autocorrelation | 1 | 0 | 0 | 9 | 0,944 | -0,146 | -0,638 |
| EMA | ema200_spell_max | duration | 1 | 0 | 0 | 13 | 0,543 | -0,0844 | -0,246 |
| EMA | ema20_spell_max | duration | 1 | 0 | 0 | 11 | -0,429 | -0,433 | -0,872 |
| EMA | trend_align_entry_rate | event_frequency | 1 | 0 | 4 | 3 | -1,14 | 1,26 | 5,1 |
| EMA | trend_align_spell_p90 | duration | 1 | 0 | 2 | 5 | 1,74 | -0,0983 | -3,1 |
| MACD | macd_hist_turn_rate | event_frequency | 1 | 0 | 2 | 3 | -3,79 | 1,18 | 7,34 |
| RSI | rsi_frac_high | state_frequency | 1 | 0 | 0 | 3 | -0,956 | -1,98 | -7,61 |
| RSI | rsi_frac_low | state_frequency | 1 | 0 | 1 | 4 | 0,127 | -1,06 | -7,16 |
| RSI | rsi_high_entry_rate | event_frequency | 1 | 0 | 0 | 6 | 0,476 | -1,37 | -3,67 |
| RSI | rsi_low_entry_rate | event_frequency | 1 | 0 | 2 | 5 | 1,43 | 0,242 | -2,05 |
| RSI | rsi_p_mid_high | transition_probability | 1 | 0 | 0 | 5 | 0,333 | -1,45 | -4,22 |
| RSI | rsi_p_mid_low | transition_probability | 1 | 0 | 1 | 5 | 1,25 | 0,136 | -2,87 |
| RSI | rsi_q05 | distribution_location | 1 | 0 | 2 | 4 | -0,256 | 1,13 | 6,84 |
| RSI | rsi_q95 | distribution_location | 1 | 0 | 1 | 2 | -1,36 | -2 | -7,08 |
| ADX | adx_acf1 | autocorrelation | 0 | 0 | 0 | 8 | 1,66 | 0,932 | 1,27 |
| ADX | adx_acf10 | autocorrelation | 0 | 0 | 0 | 9 | 0,867 | 0,0331 | -0,328 |
| ADX | adx_acf50 | autocorrelation | 0 | 0 | 0 | 6 | -2,6 | -2,08 | -2,71 |
| ADX | adx_di_cross_rate | event_frequency | 0 | 0 | 1 | 1 | -7,14 | -5,29 | -3,21 |
| ADX | adx_di_spell_mean | duration | 0 | 0 | 1 | 1 | 8,42 | 5,91 | 3,63 |
| ADX | adx_entropy3 | entropy | 0 | 0 | 3 | 1 | -7,5 | -4,42 | -0,784 |
| ADX | adx_entropy_rate3 | entropy | 0 | 0 | 0 | 6 | -3,24 | -0,904 | -2,38 |
| ADX | adx_frac_notrend | state_frequency | 0 | 0 | 1 | 2 | -4,12 | -2,73 | 0,235 |
| ADX | adx_frac_trend | state_frequency | 0 | 0 | 2 | 2 | 5,45 | 3,46 | 0,779 |
| ADX | adx_mean | distribution_location | 0 | 0 | 2 | 2 | 7,43 | 5,45 | 0,774 |
| ADX | adx_notrend_spell_mean | duration | 0 | 0 | 2 | 5 | -1,42 | -1,41 | 1,22 |
| ADX | adx_p_notrend_notrend | transition_probability | 0 | 0 | 2 | 5 | -1,49 | -1,44 | 1,09 |
| ADX | adx_p_trend_trend | transition_probability | 0 | 0 | 3 | 3 | 4,49 | 2,96 | 0,756 |
| ADX | adx_q05 | distribution_location | 0 | 0 | 0 | 4 | 0,795 | 2,51 | -1,9 |
| ADX | adx_q95 | distribution_location | 0 | 0 | 0 | 5 | 5,19 | 3,62 | 1,29 |
| ADX | adx_rise_spell_mean | duration | 0 | 0 | 2 | 4 | 5,09 | 2,57 | -0,801 |
| ADX | adx_rising_frac | state_frequency | 0 | 0 | 0 | 4 | -7,38 | -5,76 | -7,07 |
| ADX | adx_sd | distribution_scale | 0 | 0 | 2 | 5 | 4,56 | 2,57 | 3,28 |
| ADX | adx_trend_entry_rate | event_frequency | 0 | 0 | 0 | 8 | -0,658 | -0,495 | -1,56 |


### Verteilungsabstände: Anteil BH-signifikant je Indikatorgröße, Maß und Nullmodell (Entwicklung)

| signal | distance | M0 | M1 | M2_L10 | M2_L100 | M2_L500 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|---|---|---|
| dist_adx | JSD | 86,7 % | 60,0 % | 40,0 % | 20,0 % | 0,0 % | 80,0 % | 80,0 % | 53,3 % |
| dist_adx | KS | 86,7 % | 53,3 % | 40,0 % | 13,3 % | 0,0 % | 73,3 % | 73,3 % | 60,0 % |
| dist_adx | W1 | 86,7 % | 46,7 % | 40,0 % | 6,7 % | 0,0 % | 73,3 % | 73,3 % | 60,0 % |
| dist_bw_n | JSD | 93,3 % | 86,7 % | 66,7 % | 66,7 % | 0,0 % | 60,0 % | 60,0 % | 86,7 % |
| dist_bw_n | KS | 93,3 % | 86,7 % | 60,0 % | 60,0 % | 0,0 % | 66,7 % | 66,7 % | 86,7 % |
| dist_bw_n | W1 | 86,7 % | 80,0 % | 60,0 % | 60,0 % | 0,0 % | 60,0 % | 60,0 % | 86,7 % |
| dist_d20 | JSD | 86,7 % | 86,7 % | 46,7 % | 40,0 % | 0,0 % | 60,0 % | 66,7 % | 80,0 % |
| dist_d20 | KS | 73,3 % | 80,0 % | 6,7 % | 26,7 % | 0,0 % | 53,3 % | 60,0 % | 73,3 % |
| dist_d20 | W1 | 66,7 % | 86,7 % | 0,0 % | 20,0 % | 0,0 % | 53,3 % | 53,3 % | 73,3 % |
| dist_d200 | JSD | 40,0 % | 53,3 % | 40,0 % | 6,7 % | 0,0 % | 46,7 % | 46,7 % | 33,3 % |
| dist_d200 | KS | 40,0 % | 53,3 % | 13,3 % | 0,0 % | 0,0 % | 40,0 % | 40,0 % | 46,7 % |
| dist_d200 | W1 | 33,3 % | 46,7 % | 20,0 % | 0,0 % | 0,0 % | 33,3 % | 33,3 % | 53,3 % |
| dist_d50 | JSD | 60,0 % | 80,0 % | 46,7 % | 13,3 % | 0,0 % | 53,3 % | 53,3 % | 73,3 % |
| dist_d50 | KS | 53,3 % | 66,7 % | 26,7 % | 6,7 % | 0,0 % | 46,7 % | 46,7 % | 66,7 % |
| dist_d50 | W1 | 53,3 % | 66,7 % | 20,0 % | 0,0 % | 0,0 % | 40,0 % | 40,0 % | 73,3 % |
| dist_di_diff | JSD | 80,0 % | 73,3 % | 46,7 % | 0,0 % | 0,0 % | 53,3 % | 53,3 % | 73,3 % |
| dist_di_diff | KS | 53,3 % | 73,3 % | 33,3 % | 0,0 % | 0,0 % | 46,7 % | 53,3 % | 73,3 % |
| dist_di_diff | W1 | 60,0 % | 73,3 % | 33,3 % | 0,0 % | 0,0 % | 53,3 % | 53,3 % | 73,3 % |
| dist_hist_n | JSD | 80,0 % | 80,0 % | 53,3 % | 40,0 % | 0,0 % | 46,7 % | 40,0 % | 66,7 % |
| dist_hist_n | KS | 80,0 % | 66,7 % | 60,0 % | 53,3 % | 0,0 % | 53,3 % | 53,3 % | 46,7 % |
| dist_hist_n | W1 | 80,0 % | 73,3 % | 60,0 % | 46,7 % | 0,0 % | 53,3 % | 46,7 % | 66,7 % |
| dist_macd_n | JSD | 60,0 % | 73,3 % | 40,0 % | 20,0 % | 0,0 % | 53,3 % | 53,3 % | 73,3 % |
| dist_macd_n | KS | 53,3 % | 73,3 % | 26,7 % | 13,3 % | 0,0 % | 40,0 % | 46,7 % | 66,7 % |
| dist_macd_n | W1 | 53,3 % | 73,3 % | 20,0 % | 0,0 % | 0,0 % | 40,0 % | 40,0 % | 66,7 % |
| dist_pctb | JSD | 86,7 % | 80,0 % | 60,0 % | 6,7 % | 0,0 % | 73,3 % | 73,3 % | 73,3 % |
| dist_pctb | KS | 53,3 % | 80,0 % | 26,7 % | 0,0 % | 0,0 % | 53,3 % | 60,0 % | 66,7 % |
| dist_pctb | W1 | 66,7 % | 80,0 % | 33,3 % | 0,0 % | 0,0 % | 53,3 % | 53,3 % | 73,3 % |
| dist_rsi | JSD | 66,7 % | 86,7 % | 53,3 % | 6,7 % | 0,0 % | 53,3 % | 60,0 % | 73,3 % |
| dist_rsi | KS | 53,3 % | 80,0 % | 40,0 % | 0,0 % | 0,0 % | 53,3 % | 53,3 % | 73,3 % |
| dist_rsi | W1 | 60,0 % | 86,7 % | 40,0 % | 0,0 % | 0,0 % | 46,7 % | 46,7 % | 73,3 % |


## 5. Experiment C — Random-Series-Illusion
Reale Werte (Median über 15 Serien, Entwicklung) und Erwartungswerte unter den Nullmodellen; letzte Spalten: Zahl der Serien, deren realer Wert außerhalb des zentralen 95 %-Bandes liegt.


| Signal / Muster | Statistik | real (Median 15 Serien) | M0: E_H0 (Median) | M1: E_H0 (Median) | M3: E_H0 (Median) | M5: E_H0 (Median) | Serien real außerhalb M0-95%-Band | … außerhalb M3-Band |
|---|---|---|---|---|---|---|---|---|
| Zeitanteil ADX > 25 ("Trend") | adx_frac_trend | 0,495 | 0,408 | 0,508 | 0,427 | 0,486 | 14 | 11 |
| mittlere Dauer ADX>25-Phase (Kerzen) | adx_trend_spell_mean | 28,4 | 23,2 | 27,8 | 25 | 26,5 | 12 | 9 |
| Zeitanteil Kurs>EMA20>EMA50>EMA200 | trend_align_frac_bull | 0,257 | 0,249 | 0,255 | 0,265 | 0,261 | 1 | 4 |
| mittlere Dauer einer EMA-Trendausrichtung | trend_align_spell_mean | 8,84 | 8,46 | 10,1 | 9,14 | 9,89 | 9 | 9 |
| "Support/Widerstand" EMA20 hält 5 Kerzen | ema20_sr_hold_prob | 0,386 | 0,39 | 0,432 | 0,408 | 0,431 | 7 | 8 |
| "Support/Widerstand" EMA50 hält 5 Kerzen | ema50_sr_hold_prob | 0,411 | 0,416 | 0,455 | 0,431 | 0,461 | 5 | 5 |
| Zeitanteil RSI > 70 | rsi_frac_high | 0,0458 | 0,049 | 0,088 | 0,0604 | 0,0723 | 9 | 8 |
| Zeitanteil RSI < 30 | rsi_frac_low | 0,0422 | 0,0425 | 0,0766 | 0,0498 | 0,0667 | 9 | 9 |
| MACD-Signalkreuzungen je 1000 Kerzen | macd_signal_cross_rate | 76,6 | 81,9 | 76,4 | 78,6 | 78,1 | 11 | 4 |
| Bollinger-Ausbrüche nach oben je 1000 Kerzen | bb_break_upper_rate | 30 | 32,2 | 30,5 | 31,5 | 31,2 | 8 | 7 |
| Bandbreiten-Kompressionen je 1000 Kerzen | bb_squeeze_rate | 27 | 21 | 22,1 | 33,6 | 22 | 13 | 9 |
| P(Anstieg in 10 Kerzen / RSI verlässt <30) | sig_rsi_oversold_success | 0,509 | 0,505 | 0,51 | 0,513 | 0,497 | 5 | 6 |
| P(Rückgang in 10 Kerzen / RSI verlässt >70) | sig_rsi_overbought_success | 0,502 | 0,498 | 0,495 | 0,492 | 0,465 | 5 | 4 |
| P(Anstieg in 10 / MACD-Kreuzung aufwärts) | sig_macd_bull_cross_success | 0,503 | 0,504 | 0,506 | 0,509 | 0,492 | 2 | 5 |
| P(Anstieg in 10 / Ausbruch über oberes Band) | sig_bb_breakout_up_success | 0,475 | 0,503 | 0,506 | 0,509 | 0,491 | 7 | 6 |
| P(Anstieg in 10 / EMA20 kreuzt EMA50 aufwärts) | sig_ema_golden_success | 0,479 | 0,503 | 0,507 | 0,514 | 0,498 | 5 | 5 |
| P(Bewegung in DI-Richtung / ADX kreuzt 25) | sig_adx_trend_follow_success | 0,483 | 0,5 | 0,5 | 0,5 | 0,499 | 6 | 6 |


### Dieselben Statistiken je Zeitebene (Median über Assets): real vs. M0

| signal | real 5m | M0 5m | real 15m | M0 15m | real 1h | M0 1h | real 4h | M0 4h | real 1d | M0 1d |
|---|---|---|---|---|---|---|---|---|---|---|
| adx_frac_trend | 0,435 | 0,395 | 0,466 | 0,402 | 0,503 | 0,409 | 0,515 | 0,416 | 0,607 | 0,432 |
| adx_trend_spell_mean | 25,2 | 22,8 | 26,6 | 23 | 30,2 | 23,2 | 28,4 | 23,4 | 33,1 | 24 |
| bb_break_upper_rate | 29,6 | 31,1 | 29,8 | 31,4 | 29 | 32,2 | 31 | 33,8 | 36 | 38,5 |
| bb_squeeze_rate | 26,3 | 21 | 27 | 21 | 29,8 | 21 | 26,3 | 21 | 29,3 | 21 |
| ema20_sr_hold_prob | 0,372 | 0,39 | 0,369 | 0,392 | 0,386 | 0,39 | 0,408 | 0,39 | 0,451 | 0,386 |
| ema50_sr_hold_prob | 0,399 | 0,416 | 0,411 | 0,418 | 0,433 | 0,417 | 0,42 | 0,414 | 0,364 | 0,411 |
| macd_signal_cross_rate | 79,7 | 81,9 | 78,7 | 81,9 | 75,4 | 81,9 | 75,8 | 81,8 | 66,8 | 81,2 |
| rsi_frac_high | 0,0393 | 0,0467 | 0,0442 | 0,0474 | 0,0599 | 0,049 | 0,0702 | 0,0522 | 0,0983 | 0,0619 |
| rsi_frac_low | 0,0371 | 0,0449 | 0,0411 | 0,0441 | 0,0507 | 0,0425 | 0,06 | 0,0396 | 0,0448 | 0,0306 |
| sig_adx_trend_follow_success | 0,442 | 0,5 | 0,451 | 0,499 | 0,5 | 0,499 | 0,485 | 0,5 | 0,667 | 0,504 |
| sig_bb_breakout_up_success | 0,442 | 0,501 | 0,454 | 0,502 | 0,502 | 0,504 | 0,516 | 0,507 | 0,551 | 0,513 |
| sig_ema_golden_success | 0,464 | 0,501 | 0,463 | 0,502 | 0,516 | 0,503 | 0,5 | 0,508 | 0,667 | 0,531 |
| sig_macd_bull_cross_success | 0,499 | 0,501 | 0,497 | 0,502 | 0,503 | 0,504 | 0,525 | 0,508 | 0,52 | 0,522 |
| sig_rsi_overbought_success | 0,53 | 0,499 | 0,511 | 0,498 | 0,476 | 0,497 | 0,429 | 0,495 | 0,421 | 0,497 |
| sig_rsi_oversold_success | 0,552 | 0,501 | 0,553 | 0,502 | 0,509 | 0,505 | 0,453 | 0,511 | 0,412 | 0,546 |
| trend_align_frac_bull | 0,249 | 0,245 | 0,261 | 0,247 | 0,266 | 0,249 | 0,257 | 0,255 | 0,316 | 0,274 |
| trend_align_spell_mean | 7,81 | 8,46 | 8,18 | 8,46 | 8,84 | 8,46 | 10,7 | 8,46 | 10,8 | 8,54 |

Zufällig gewähltes Chart-Fenster (Seed fest): Auflösung im Bericht, Abbildung „Welche Reihe ist real?“.


## 6. Experiment B — prognostischer Informationsgehalt

### Mutual Information je Familie und Ziel — Entwicklung

| Familie | Ziel | Tests | Anteil MI signifikant (BH) | Median MI_korr (mbit) | Max MI_korr (mbit) | Median Anteil an H(Y) | Anteil CMI|Benchmark sign. (BH) | Median CMI_korr (mbit) | Median MI_korr unter M1 (mbit) | Median MI_korr unter M3 (mbit) |
|---|---|---|---|---|---|---|---|---|---|---|
| ADX | absret | 225 | 64,4 % | 2,66 | 16,1 | 0,1 % | 42,7 % | 1,03 | -0,0139 | 0,931 |
| ADX | ret | 225 | 68,9 % | 2,71 | 66 | 0,1 % | 45,3 % | 0,859 | 0,434 | 0,629 |
| ADX | rv | 225 | 77,3 % | 8,53 | 72,4 | 0,4 % | 51,1 % | 2,17 | -0,00897 | 1,56 |
| ADX | sign | 225 | 40,9 % | 0,147 | 35,8 | 0,0 % | 28,0 % | 0,187 | -0,0249 | -0,0201 |
| BB | absret | 225 | 71,1 % | 2,82 | 61 | 0,1 % | 52,9 % | 1,73 | -0,0104 | 0,499 |
| BB | ret | 225 | 72,0 % | 3,28 | 41 | 0,1 % | 40,9 % | 0,325 | 0,0354 | 0,439 |
| BB | rv | 225 | 80,0 % | 6,4 | 127 | 0,3 % | 61,3 % | 4,19 | -0,000453 | 0,823 |
| BB | sign | 225 | 46,2 % | 0,332 | 25,3 | 0,0 % | 28,0 % | -0,00547 | -0,0223 | -0,0205 |
| BENCH | absret | 600 | 77,7 % | 6,42 | 176 | 0,3 % | – | – | -0,00617 | 6,67 |
| BENCH | ret | 600 | 66,0 % | 2,76 | 94 | 0,1 % | – | – | 0,729 | 1,65 |
| BENCH | rv | 600 | 86,0 % | 18,4 | 515 | 0,8 % | – | – | -0,00178 | 13,7 |
| BENCH | sign | 600 | 48,3 % | 0,305 | 74 | 0,0 % | – | – | -0,0159 | -0,0108 |
| EMA | absret | 375 | 65,6 % | 4,95 | 78,8 | 0,2 % | 63,7 % | 3,3 | 0,00499 | 1,31 |
| EMA | ret | 375 | 73,3 % | 5,01 | 212 | 0,2 % | 51,5 % | 2,19 | 0,0959 | 0,922 |
| EMA | rv | 375 | 74,1 % | 13,5 | 203 | 0,6 % | 68,0 % | 7,4 | 0,0164 | 2,32 |
| EMA | sign | 375 | 55,2 % | 0,851 | 147 | 0,1 % | 39,7 % | 0,273 | -0,0106 | -0,0155 |
| MACD | absret | 225 | 53,8 % | 0,935 | 30,6 | 0,0 % | 34,2 % | 0,597 | -0,00392 | 0,875 |
| MACD | ret | 225 | 63,6 % | 2,01 | 59 | 0,1 % | 51,1 % | 0,98 | 0,00901 | 0,613 |
| MACD | rv | 225 | 66,2 % | 5,23 | 124 | 0,2 % | 50,7 % | 1,23 | -0,00579 | 1,4 |
| MACD | sign | 225 | 49,8 % | 0,366 | 20,6 | 0,0 % | 28,9 % | 0,211 | -0,0292 | -0,0258 |
| RSI | absret | 150 | 66,0 % | 3,29 | 21,9 | 0,1 % | 56,0 % | 2,65 | -0,00811 | 0,416 |
| RSI | ret | 150 | 73,3 % | 4,54 | 22,3 | 0,2 % | 36,7 % | -0,723 | 0,254 | 0,228 |
| RSI | rv | 150 | 78,0 % | 8,94 | 57,6 | 0,4 % | 72,7 % | 6,09 | -0,00198 | 0,843 |
| RSI | sign | 150 | 54,0 % | 0,723 | 26,5 | 0,1 % | 23,3 % | -0,229 | -0,0225 | -0,0189 |


### Mutual Information je Familie und Ziel — Holdout

| Familie | Ziel | Tests | Anteil MI signifikant (BH) | Median MI_korr (mbit) | Max MI_korr (mbit) | Median Anteil an H(Y) | Anteil CMI|Benchmark sign. (BH) | Median CMI_korr (mbit) |
|---|---|---|---|---|---|---|---|---|
| ADX | absret | 225 | 65,3 % | 4,32 | 25,8 | 0,2 % | 30,7 % | 1,13 |
| ADX | ret | 225 | 55,1 % | 2,31 | 113 | 0,1 % | 0,0 % | 0,00367 |
| ADX | rv | 225 | 77,3 % | 11,4 | 53,7 | 0,6 % | 45,3 % | 2,37 |
| ADX | sign | 225 | 33,3 % | 0,399 | 59,8 | 0,0 % | 0,0 % | -0,0264 |
| BB | absret | 225 | 64,9 % | 3,58 | 27,6 | 0,2 % | 43,6 % | 2,16 |
| BB | ret | 225 | 60,0 % | 3,53 | 43,9 | 0,2 % | 25,3 % | -1,35 |
| BB | rv | 225 | 76,9 % | 7,01 | 56,4 | 0,4 % | 48,4 % | 5,76 |
| BB | sign | 225 | 35,1 % | 0,265 | 44,8 | 0,0 % | 0,0 % | -0,265 |
| BENCH | absret | 600 | 69,3 % | 7,37 | 131 | 0,3 % | – | – |
| BENCH | ret | 600 | 47,0 % | 2,24 | 65,1 | 0,1 % | – | – |
| BENCH | rv | 600 | 78,7 % | 16,1 | 342 | 0,8 % | – | – |
| BENCH | sign | 600 | 27,7 % | 0,0641 | 25,1 | 0,0 % | – | – |
| EMA | absret | 375 | 69,3 % | 6,84 | 52,4 | 0,3 % | 53,9 % | 3,52 |
| EMA | ret | 375 | 62,7 % | 3,63 | 29,3 | 0,2 % | 36,5 % | 1,02 |
| EMA | rv | 375 | 78,1 % | 15,7 | 113 | 0,8 % | 66,7 % | 7,37 |
| EMA | sign | 375 | 51,5 % | 0,911 | 23,6 | 0,1 % | 23,2 % | 0,0789 |
| MACD | absret | 225 | 51,6 % | 2,48 | 36,9 | 0,1 % | 32,4 % | 1,15 |
| MACD | ret | 225 | 51,1 % | 1,41 | 58,6 | 0,1 % | 25,8 % | -0,0144 |
| MACD | rv | 225 | 55,1 % | 5,69 | 58,7 | 0,3 % | 40,9 % | 2,12 |
| MACD | sign | 225 | 46,7 % | 0,382 | 28,6 | 0,0 % | 0,0 % | -0,117 |
| RSI | absret | 150 | 68,7 % | 4,64 | 32,9 | 0,2 % | 54,0 % | 2,67 |
| RSI | ret | 150 | 64,0 % | 3,7 | 16,8 | 0,2 % | 22,7 % | -4,48 |
| RSI | rv | 150 | 80,0 % | 11,7 | 67,2 | 0,6 % | 62,0 % | 6,37 |
| RSI | sign | 150 | 48,0 % | 0,323 | 7,62 | 0,0 % | 0,0 % | -1,12 |


### Richtungswahrscheinlichkeit und Mittelwert je Zustand und Zeitebene, Horizont 1 — Entwicklung

| Zustand | ΔP(up) in Prozentpunkten 5m | ΔP(up) in Prozentpunkten 15m | ΔP(up) in Prozentpunkten 1h | ΔP(up) in Prozentpunkten 4h | ΔP(up) in Prozentpunkten 1d | Δ Mittel (std.) 5m | Δ Mittel (std.) 15m | Δ Mittel (std.) 1h | Δ Mittel (std.) 4h | Δ Mittel (std.) 1d |
|---|---|---|---|---|---|---|---|---|---|---|
| ADX:<20 | -0,103 | -0,102 | -0,373 | -1,75 | 0,34 | 0,000923 | 0,0016 | 0,0127 | -0,00935 | -0,00136 |
| ADX:trend_down(>25,-DI>+DI) | 2,35 | 2,07 | 1,12 | 0,424 | 0,118 | 0,00117 | -0,00266 | -0,0259 | -0,0495 | -0,0247 |
| ADX:trend_up(>25,+DI>-DI) | -1,99 | -1,92 | -0,611 | -0,0947 | -1,18 | 0,00432 | 0,0135 | 0,0298 | 0,0359 | 0,059 |
| BB:close<lower | 6,19 | 6,53 | 4,77 | 0,878 | 6,45 | 0,00427 | 0,0066 | -0,0234 | -0,186 | -0,205 |
| BB:close>upper | -4,68 | -4,73 | -4,87 | -1,16 | -1,5 | 0,0217 | 0,0278 | 0,0681 | 0,149 | 0,0732 |
| EMA:bear_alignment | 2 | 2,02 | 1,47 | -0,204 | 0,543 | -0,0102 | -0,0287 | -0,0395 | -0,0567 | 0,0191 |
| EMA:bull_alignment | -2,6 | -2,78 | -1,94 | 0,369 | 3,61 | 0,000109 | 0,0129 | 0,0294 | 0,092 | 0,131 |
| EMA:close>EMA200 | -1,47 | -0,908 | -0,0922 | 1,31 | 4,8 | 0,00659 | 0,0191 | 0,0375 | 0,0707 | 0,0762 |
| EMA:cross_up_EMA50 | -3,7 | -3,96 | -4,17 | -4,21 | -12,8 | -0,0379 | -0,00118 | 0,00543 | -0,041 | -0,0822 |
| MACD:hist>0 | -2,69 | -3,94 | -3,12 | -1,83 | -3,31 | 0,00773 | 0,00784 | 0,023 | 0,0337 | 0,0801 |
| MACD:signal_cross_down | 2,2 | 3,07 | 4,63 | 6,02 | 13,6 | 0,00412 | -0,0208 | -0,0162 | 0,0163 | -0,0452 |
| MACD:signal_cross_up | -2,68 | -3,37 | -3,82 | -1,61 | 4,69 | -0,013 | 0,0341 | 0,0154 | 0,0129 | 0,156 |
| MACD:zero_cross_up | -3,73 | -4,65 | -2,29 | -4,53 | -4,02 | -0,0207 | 0,0156 | -0,00825 | 0,107 | 0,0773 |
| RSI:<30 | 4,91 | 5,59 | 4,4 | 2,75 | 13,5 | 0,00813 | -0,0076 | -0,0366 | -0,0952 | 0,219 |
| RSI:>70 | -3,5 | -3,91 | -3,38 | -2,28 | -2,61 | 0,0245 | 0,048 | 0,0609 | 0,0822 | 0,0554 |
| RSI:exit_<30 | -0,123 | 2,35 | -3,73 | 1,44 | -11 | -0,0403 | 0,035 | -0,0624 | -0,00429 | -0,113 |
| RSI:exit_>70 | 0,717 | 0,425 | 8,96 | 6,25 | 10,9 | 0,0334 | -0,00158 | 0,122 | 0,0699 | 0,232 |


### Richtungswahrscheinlichkeit und Mittelwert je Zustand und Zeitebene, Horizont 5 — Entwicklung

| Zustand | ΔP(up) in Prozentpunkten 5m | ΔP(up) in Prozentpunkten 15m | ΔP(up) in Prozentpunkten 1h | ΔP(up) in Prozentpunkten 4h | ΔP(up) in Prozentpunkten 1d | Δ Mittel (std.) 5m | Δ Mittel (std.) 15m | Δ Mittel (std.) 1h | Δ Mittel (std.) 4h | Δ Mittel (std.) 1d |
|---|---|---|---|---|---|---|---|---|---|---|
| ADX:<20 | -0,322 | -0,471 | -0,663 | -0,497 | 2,42 | -0,00339 | -0,00216 | 0,0213 | -0,0291 | 0,0557 |
| ADX:trend_down(>25,-DI>+DI) | 5,14 | 4,86 | 2,57 | 1,88 | 1,52 | 0,00504 | -0,0113 | -0,0536 | -0,0959 | -0,0173 |
| ADX:trend_up(>25,+DI>-DI) | -4,56 | -3,43 | -1,2 | -1,65 | -0,697 | 0,0097 | 0,0256 | 0,0719 | 0,0638 | 0,0887 |
| BB:close<lower | 6,3 | 7,51 | 3,99 | -1,49 | 1,75 | 0,00636 | 0,0136 | -0,0703 | -0,275 | -0,119 |
| BB:close>upper | -5,2 | -5,29 | -2,57 | 3,57 | -2,19 | 0,0306 | 0,0377 | 0,096 | 0,166 | 0,156 |
| EMA:bear_alignment | 4,34 | 3,58 | 2,45 | -0,79 | 3,16 | -0,0271 | -0,0408 | -0,0598 | -0,126 | -0,0198 |
| EMA:bull_alignment | -5,06 | -5,12 | -1,97 | 1,85 | 5,13 | 0,0187 | 0,0305 | 0,0821 | 0,166 | 0,262 |
| EMA:close>EMA200 | -3,3 | -2,34 | -0,0146 | 2,65 | 2,96 | 0,0264 | 0,0481 | 0,0718 | 0,14 | 0,143 |
| EMA:cross_up_EMA50 | -1,8 | -2,35 | -1,57 | 2,93 | -13,4 | -0,0116 | 0,0124 | 0,0103 | 0,0323 | -0,27 |
| MACD:hist>0 | -3,5 | -4,46 | -2,01 | -0,802 | 0,0469 | 0,0194 | 0,00211 | 0,0467 | 0,0164 | 0,118 |
| MACD:signal_cross_down | 0,99 | 0,864 | 1,96 | 2 | 1,71 | -0,00663 | -0,0194 | -0,0113 | 0,00657 | -0,223 |
| MACD:signal_cross_up | -1,19 | -2,35 | -1,99 | 2,64 | 4,19 | -0,00861 | 0,00497 | 0,0167 | 0,0844 | 0,0323 |
| MACD:zero_cross_up | -2,96 | -5 | -0,964 | 0,879 | -12,9 | -0,00294 | 0,0115 | 0,0695 | 0,0614 | -0,245 |
| RSI:<30 | 7,01 | 7,04 | 2,09 | 3,85 | 24,2 | 0,0209 | 0,0248 | -0,124 | -0,0942 | 0,295 |
| RSI:>70 | -5,28 | -4,13 | -1,05 | -1,51 | -2,83 | 0,0237 | 0,0759 | 0,138 | 0,163 | 0,131 |
| RSI:exit_<30 | 3,19 | 5,1 | -0,0652 | -1,6 | -0,949 | -0,00135 | 0,0222 | -0,104 | -0,0459 | -0,0732 |
| RSI:exit_>70 | -2,21 | -1,35 | 1,9 | -0,176 | 6,82 | 0,0429 | 0,0436 | 0,0823 | 0,142 | 0,212 |


### Richtungswahrscheinlichkeit und Mittelwert je Zustand und Zeitebene, Horizont 20 — Entwicklung

| Zustand | ΔP(up) in Prozentpunkten 5m | ΔP(up) in Prozentpunkten 15m | ΔP(up) in Prozentpunkten 1h | ΔP(up) in Prozentpunkten 4h | ΔP(up) in Prozentpunkten 1d | Δ Mittel (std.) 5m | Δ Mittel (std.) 15m | Δ Mittel (std.) 1h | Δ Mittel (std.) 4h | Δ Mittel (std.) 1d |
|---|---|---|---|---|---|---|---|---|---|---|
| ADX:<20 | -0,803 | -0,456 | -0,528 | -3,82 | -2,38 | -0,00523 | 0,00124 | 0,034 | -0,0336 | -0,0993 |
| ADX:trend_down(>25,-DI>+DI) | 6,27 | 3,69 | 2,71 | 0,729 | -1,38 | -0,0024 | -0,0538 | -0,0445 | -0,198 | -0,0493 |
| ADX:trend_up(>25,+DI>-DI) | -5,17 | -3,3 | -3,08 | 1,02 | 5,52 | 0,022 | 0,0657 | 0,0806 | 0,141 | 0,184 |
| BB:close<lower | 6,32 | 4,98 | 0,57 | -1,47 | -2,23 | 0,0052 | 0,00106 | -0,134 | -0,212 | -0,223 |
| BB:close>upper | -5,67 | -4,85 | 2,41 | 3,71 | 2,26 | 0,0222 | 0,0331 | 0,183 | 0,164 | 0,171 |
| EMA:bear_alignment | 5,79 | 3,39 | 3,41 | -2,88 | 6,45 | -0,0275 | -0,0707 | -0,0997 | -0,265 | -0,128 |
| EMA:bull_alignment | -6,71 | -4,61 | -1,43 | 5,98 | 11,3 | 0,0301 | 0,0724 | 0,161 | 0,297 | 0,392 |
| EMA:close>EMA200 | -5,16 | -2,3 | -0,858 | 5,6 | 8,16 | 0,0412 | 0,0908 | 0,116 | 0,267 | 0,221 |
| EMA:cross_up_EMA50 | -1,03 | -0,429 | -0,86 | -4,16 | -17,6 | -0,00987 | 0,00601 | 0,00652 | -0,00142 | -0,313 |
| MACD:hist>0 | -3,26 | -2,97 | -0,332 | -0,0868 | 2,9 | -0,0209 | 0,000143 | 0,0562 | 0,0312 | 0,113 |
| MACD:signal_cross_down | 0,409 | 0,686 | -1,56 | 0,591 | 0,326 | -0,0121 | -0,0129 | -0,0663 | 0,0192 | 0,138 |
| MACD:signal_cross_up | -0,433 | 0,0835 | 2,2 | -1,26 | -6,93 | 0,000602 | 0,013 | 0,0579 | 0,0606 | 0,00973 |
| MACD:zero_cross_up | -1,52 | -1,92 | 0,392 | -0,504 | -3,74 | 0,0216 | 0,0152 | 0,0905 | 0,0557 | -0,118 |
| RSI:<30 | 6,61 | 2,84 | -1,68 | -6,04 | 1,37 | 0,0105 | -0,0613 | -0,238 | -0,296 | 0,0965 |
| RSI:>70 | -3,91 | -1,77 | 3,83 | 8,34 | -5,75 | 0,0688 | 0,126 | 0,17 | 0,245 | -0,161 |
| RSI:exit_<30 | 5,9 | 3,98 | 1,76 | -1,92 | -11,3 | 0,0158 | -0,0221 | -0,113 | -0,171 | 0,0255 |
| RSI:exit_>70 | -5,08 | -2,36 | 0,268 | 6,49 | 8,4 | 0,0286 | 0,0573 | 0,063 | 0,186 | 0,273 |


### Richtungswahrscheinlichkeit und Mittelwert je Zustand und Zeitebene, Horizont 1 — Holdout

| Zustand | ΔP(up) in Prozentpunkten 5m | ΔP(up) in Prozentpunkten 15m | ΔP(up) in Prozentpunkten 1h | ΔP(up) in Prozentpunkten 4h | ΔP(up) in Prozentpunkten 1d | Δ Mittel (std.) 5m | Δ Mittel (std.) 15m | Δ Mittel (std.) 1h | Δ Mittel (std.) 4h | Δ Mittel (std.) 1d |
|---|---|---|---|---|---|---|---|---|---|---|
| ADX:<20 | -0,0971 | -0,366 | 0,841 | 0,953 | 1,2 | 0,00584 | 0,00918 | -0,0026 | 0,000342 | 0,136 |
| ADX:trend_down(>25,-DI>+DI) | 2,45 | 2,37 | 0,564 | 0,361 | -6,09 | -0,0047 | -0,0144 | -0,0122 | -0,00953 | -0,145 |
| ADX:trend_up(>25,+DI>-DI) | -2,28 | -2,21 | -2,67 | -1,09 | -3,29 | 0,00267 | 0,0109 | 0,0181 | -0,00968 | 0,00434 |
| BB:close<lower | 5,05 | 6,12 | 4,06 | 2,51 | -0,382 | -0,000426 | -0,0238 | -0,0321 | -0,0739 | -0,0466 |
| BB:close>upper | -4,82 | -6,17 | -3,16 | -3,75 | 3,27 | -0,0157 | -0,00365 | 0,0501 | -0,0189 | 0,0733 |
| EMA:bear_alignment | 2,86 | 3,1 | 1,73 | 2,65 | -2,9 | -0,000492 | -0,00798 | -0,0204 | -0,0232 | -0,0629 |
| EMA:bull_alignment | -2,34 | -3 | -1,6 | -2,44 | 0,682 | 0,00707 | 0,00777 | 0,0124 | 0,0336 | 0,0288 |
| EMA:close>EMA200 | -1,74 | -2,36 | -0,829 | -0,591 | 2,07 | 0,0104 | 0,017 | 0,0128 | 0,0501 | 0,0407 |
| EMA:cross_up_EMA50 | -0,651 | -2,03 | 0,24 | -2,69 | 0,888 | 0,00906 | 0,0129 | 0,0919 | 0,0156 | -0,0276 |
| MACD:hist>0 | -2,23 | -2,61 | -2,46 | -2,25 | 1,11 | 0,00162 | 0,000573 | 0,00717 | 0,0255 | 0,0539 |
| MACD:signal_cross_down | 1 | 4,31 | -0,0287 | -2,68 | 1,19 | 0,000764 | 0,0146 | -0,0119 | -0,0498 | -0,0525 |
| MACD:signal_cross_up | -1,63 | -3,01 | 0,133 | -4,49 | 2,7 | -0,00232 | -0,00631 | 0,0593 | -0,0431 | 0,0747 |
| MACD:zero_cross_up | -1,86 | -3,93 | -1,55 | 0,692 | 5,78 | -0,00965 | 0,0114 | 0,054 | -0,0603 | 0,154 |
| RSI:<30 | 4,58 | 3,81 | 3,75 | 1,46 | -8,14 | 0,0145 | -0,0111 | 0,0287 | -0,1 | -0,194 |
| RSI:>70 | -5,17 | -4,32 | -4,94 | -2,74 | 5,33 | -0,0202 | 0,0122 | 0,0492 | 0,114 | 0,265 |
| RSI:exit_<30 | 0,893 | 2,47 | -0,121 | 10,7 | -15,9 | -0,0235 | -0,00714 | -0,00178 | 0,152 | -0,588 |
| RSI:exit_>70 | -2,4 | 0,577 | -0,084 | -4,46 | -0,145 | -0,0175 | -0,0173 | -0,0411 | 0,0786 | -0,258 |


### Richtungswahrscheinlichkeit und Mittelwert je Zustand und Zeitebene, Horizont 5 — Holdout

| Zustand | ΔP(up) in Prozentpunkten 5m | ΔP(up) in Prozentpunkten 15m | ΔP(up) in Prozentpunkten 1h | ΔP(up) in Prozentpunkten 4h | ΔP(up) in Prozentpunkten 1d | Δ Mittel (std.) 5m | Δ Mittel (std.) 15m | Δ Mittel (std.) 1h | Δ Mittel (std.) 4h | Δ Mittel (std.) 1d |
|---|---|---|---|---|---|---|---|---|---|---|
| ADX:<20 | -0,0569 | -0,213 | 0,096 | -1,86 | 14,5 | 0,00659 | 0,00279 | 0,0058 | 0,0165 | 0,556 |
| ADX:trend_down(>25,-DI>+DI) | 2,71 | 2,64 | 1,93 | 1,75 | -9,62 | -0,0234 | -0,0214 | -0,0284 | -0,00143 | -0,321 |
| ADX:trend_up(>25,+DI>-DI) | -2,67 | -2,61 | -3,55 | -2,6 | -2,68 | 0,0185 | 0,0156 | 0,00471 | -0,0105 | -0,0338 |
| BB:close<lower | 5,53 | 3,19 | 3,11 | 1,89 | 2,12 | -0,0041 | -0,0202 | -0,0227 | -0,0367 | -0,0541 |
| BB:close>upper | -6,52 | -4,45 | -3,24 | -4,63 | 6,99 | -0,022 | 0,0231 | 0,0596 | 0,062 | 0,157 |
| EMA:bear_alignment | 3,37 | 3,45 | 3,78 | 2,64 | 1,91 | -0,0129 | -0,0138 | -0,031 | -0,0926 | 0,0221 |
| EMA:bull_alignment | -3,89 | -4,08 | -3,13 | -5,27 | -1,1 | 0,0122 | 0,0153 | 0,0216 | 0,0423 | -0,00772 |
| EMA:close>EMA200 | -2,6 | -2,65 | -2,36 | 1,23 | -1,22 | 0,0215 | 0,0264 | 0,0199 | 0,115 | 0,074 |
| EMA:cross_up_EMA50 | -1,11 | 0,73 | -0,0372 | -1,57 | -6,48 | 0,00093 | 0,0278 | 0,00536 | 0,0345 | -0,0352 |
| MACD:hist>0 | -2,23 | -2,29 | -2,45 | -1,37 | 5,06 | 0,00443 | -0,00241 | -0,00802 | 0,053 | 0,112 |
| MACD:signal_cross_down | 1,1 | 2,19 | -1,86 | -2,9 | -0,395 | -0,00861 | 0,0137 | -0,0384 | -0,0497 | 0,106 |
| MACD:signal_cross_up | -1,61 | -0,693 | 1,4 | -7,06 | -8,69 | -0,0086 | 0,00734 | 0,0215 | -0,116 | 0,131 |
| MACD:zero_cross_up | -0,785 | -1,22 | -0,615 | -6 | 0,945 | 0,00266 | 0,0246 | 0,00363 | -0,157 | 0,2 |
| RSI:<30 | 4,93 | 2,99 | 5,42 | 0,706 | -3,99 | -0,0142 | -0,0194 | -0,000158 | -0,0719 | -0,281 |
| RSI:>70 | -5,83 | -4,11 | -1,64 | -1,99 | 7,14 | -4,19e-05 | 0,0314 | 0,0754 | 0,169 | 0,296 |
| RSI:exit_<30 | 1,36 | 1,25 | -2,69 | 4,79 | -1,54 | -0,0427 | -0,0257 | -0,1 | -0,0137 | -0,145 |
| RSI:exit_>70 | -3,09 | -2,68 | 0,191 | 1,16 | 5,67 | 0,0209 | 0,0053 | 0,0445 | 0,0488 | 0,0575 |


### Richtungswahrscheinlichkeit und Mittelwert je Zustand und Zeitebene, Horizont 20 — Holdout

| Zustand | ΔP(up) in Prozentpunkten 5m | ΔP(up) in Prozentpunkten 15m | ΔP(up) in Prozentpunkten 1h | ΔP(up) in Prozentpunkten 4h | ΔP(up) in Prozentpunkten 1d | Δ Mittel (std.) 5m | Δ Mittel (std.) 15m | Δ Mittel (std.) 1h | Δ Mittel (std.) 4h | Δ Mittel (std.) 1d |
|---|---|---|---|---|---|---|---|---|---|---|
| ADX:<20 | -0,219 | 0,752 | -0,694 | 5,44 | 30,8 | -0,00479 | 0,0126 | 0,013 | 0,133 | 0,742 |
| ADX:trend_down(>25,-DI>+DI) | 2,57 | 2,49 | 1,78 | -2,94 | -15,7 | -0,0408 | -0,0379 | -0,0658 | -0,12 | -0,464 |
| ADX:trend_up(>25,+DI>-DI) | -2,76 | -1,81 | -1,18 | -4,71 | -4,88 | 0,035 | 0,0264 | 0,0477 | 0,0181 | -0,0912 |
| BB:close<lower | 3,92 | 2,33 | 1,64 | 6,68 | -13 | 0,00411 | -0,0205 | -0,0403 | -0,0538 | -0,303 |
| BB:close>upper | -3,82 | -1,92 | -3,14 | -4,7 | -13,8 | 0,00935 | 0,00994 | 0,0443 | 0,197 | -0,111 |
| EMA:bear_alignment | 4,97 | 4,9 | 3,65 | 0,296 | 12,9 | -0,0133 | -0,0269 | -0,0745 | -0,237 | 0,342 |
| EMA:bull_alignment | -4,93 | -4,3 | -3,83 | -5,04 | -2,76 | 0,00623 | 0,0354 | 0,0591 | 0,132 | 0,18 |
| EMA:close>EMA200 | -3,39 | -4,13 | -3,9 | 2,18 | -10,8 | 0,0258 | 0,0222 | 0,0394 | 0,228 | -0,0569 |
| EMA:cross_up_EMA50 | -1,39 | -0,0938 | 1,76 | -0,387 | -3,84 | -0,00475 | 0,0206 | 0,0611 | 0,122 | -0,0635 |
| MACD:hist>0 | -1,65 | -1,14 | -0,282 | -6,82 | 11,6 | 0,00567 | -0,0135 | -0,00497 | 0,0231 | 0,3 |
| MACD:signal_cross_down | 0,166 | 1,3 | 2,09 | 2,86 | 11,4 | -0,00336 | 0,0146 | 0,0142 | -0,00776 | 0,145 |
| MACD:signal_cross_up | -1,1 | 0,302 | 0,899 | -5,69 | 0,881 | -0,00775 | 0,0186 | 0,039 | -0,0447 | 0,298 |
| MACD:zero_cross_up | -1,19 | 0,0953 | -1,48 | -9,75 | 6,93 | 0,000948 | 0,018 | 0,0399 | 0,0329 | 0,368 |
| RSI:<30 | 3,22 | 3,74 | 0,548 | 5,82 | -13,3 | -0,0263 | 0,00695 | -0,0347 | -0,11 | -0,108 |
| RSI:>70 | -4,2 | -4,15 | -2,71 | 3,23 | -3,63 | 0,0252 | 0,0465 | 0,0937 | 0,189 | 0,0368 |
| RSI:exit_<30 | 0,958 | 2,79 | 1,32 | -1,11 | -21,2 | -0,0562 | 0,0289 | -0,12 | -0,164 | -0,11 |
| RSI:exit_>70 | -3,62 | -1,17 | -5,04 | -1,99 | 9,4 | 0,00789 | -0,00499 | -0,0162 | 0,234 | 0,106 |


### Replikation der Zustandseffekte auf die Richtung (Horizont 5): Entwicklung vs. Holdout

| Zeitebene | gleiches Vorzeichen | Korrelation |
|---|---|---|
| 5m | 17 von 17 | 0,955 |
| 15m | 16 von 17 | 0,876 |
| 1h | 14 von 17 | 0,674 |
| 4h | 7 von 17 | -0,362 |
| 1d | 8 von 17 | -0,0525 |


### Bedingte Erwartungswerte gepoolt (HAC-Tests, Entwicklung)

| Zustand | Ziel | Tests | Anteil sign. (BH) | Median Differenz (std.) | Anteil Differenz > 0 |
|---|---|---|---|---|---|
| ADX:<20 | ret | 75 | 1,3 % | -0,00019 | 49,3 % |
| ADX:<20 | rv | 75 | 90,7 % | -0,176 | 1,3 % |
| ADX:<20 | sign | 75 | 10,7 % | -0,00373 | 34,7 % |
| ADX:trend_down(>25,-DI>+DI) | ret | 75 | 17,3 % | -0,0259 | 29,3 % |
| ADX:trend_down(>25,-DI>+DI) | rv | 75 | 66,7 % | 0,132 | 94,7 % |
| ADX:trend_down(>25,-DI>+DI) | sign | 75 | 50,7 % | 0,0251 | 84,0 % |
| ADX:trend_up(>25,+DI>-DI) | ret | 75 | 30,7 % | 0,0413 | 89,3 % |
| ADX:trend_up(>25,+DI>-DI) | rv | 75 | 64,0 % | 0,0777 | 93,3 % |
| ADX:trend_up(>25,+DI>-DI) | sign | 75 | 45,3 % | -0,0199 | 18,7 % |
| BB:close<lower | ret | 75 | 25,3 % | -0,0211 | 42,7 % |
| BB:close<lower | rv | 75 | 76,0 % | 0,194 | 98,7 % |
| BB:close<lower | sign | 75 | 52,0 % | 0,0473 | 77,3 % |
| BB:close>upper | ret | 75 | 38,7 % | 0,0453 | 86,7 % |
| BB:close>upper | rv | 75 | 62,7 % | 0,101 | 97,3 % |
| BB:close>upper | sign | 75 | 52,0 % | -0,0233 | 32,0 % |
| EMA:bear_alignment | ret | 75 | 45,3 % | -0,049 | 13,3 % |
| EMA:bear_alignment | rv | 75 | 72,0 % | 0,0755 | 66,7 % |
| EMA:bear_alignment | sign | 75 | 50,7 % | 0,0273 | 80,0 % |
| EMA:bull_alignment | ret | 75 | 65,3 % | 0,0707 | 90,7 % |
| EMA:bull_alignment | rv | 75 | 61,3 % | 0,0603 | 72,0 % |
| EMA:bull_alignment | sign | 75 | 49,3 % | -0,0185 | 30,7 % |
| EMA:close>EMA200 | ret | 75 | 76,0 % | 0,0683 | 92,0 % |
| EMA:close>EMA200 | rv | 75 | 77,3 % | 0,0352 | 56,0 % |
| EMA:close>EMA200 | sign | 75 | 49,3 % | -0,00858 | 40,0 % |
| EMA:cross_up_EMA50 | ret | 75 | 8,0 % | -0,00987 | 36,0 % |
| EMA:cross_up_EMA50 | rv | 75 | 64,0 % | -0,099 | 12,0 % |
| EMA:cross_up_EMA50 | sign | 75 | 45,3 % | -0,0221 | 14,7 % |
| MACD:hist>0 | ret | 75 | 20,0 % | 0,0194 | 80,0 % |
| MACD:hist>0 | rv | 75 | 37,3 % | -0,0209 | 9,3 % |
| MACD:hist>0 | sign | 75 | 46,7 % | -0,0191 | 17,3 % |
| MACD:signal_cross_down | ret | 75 | 9,3 % | -0,0159 | 24,0 % |
| MACD:signal_cross_down | rv | 75 | 14,7 % | 0,00627 | 58,7 % |
| MACD:signal_cross_down | sign | 75 | 28,0 % | 0,0143 | 78,7 % |
| MACD:signal_cross_up | ret | 75 | 9,3 % | 0,0167 | 69,3 % |
| MACD:signal_cross_up | rv | 75 | 13,3 % | -0,00687 | 34,7 % |
| MACD:signal_cross_up | sign | 75 | 32,0 % | -0,0107 | 33,3 % |
| MACD:zero_cross_up | ret | 75 | 6,7 % | 0,0214 | 62,7 % |
| MACD:zero_cross_up | rv | 75 | 50,7 % | -0,076 | 12,0 % |
| MACD:zero_cross_up | sign | 75 | 41,3 % | -0,025 | 21,3 % |
| RSI:<30 | ret | 75 | 24,0 % | 0,00813 | 54,7 % |
| RSI:<30 | rv | 75 | 86,7 % | 0,341 | 98,7 % |
| RSI:<30 | sign | 75 | 54,7 % | 0,06 | 84,0 % |
| RSI:>70 | ret | 75 | 50,7 % | 0,0692 | 86,7 % |
| RSI:>70 | rv | 75 | 89,3 % | 0,221 | 98,7 % |
| RSI:>70 | sign | 75 | 48,0 % | -0,0293 | 24,0 % |
| RSI:exit_<30 | ret | 75 | 9,3 % | -0,0297 | 28,0 % |
| RSI:exit_<30 | rv | 75 | 70,7 % | 0,209 | 88,0 % |
| RSI:exit_<30 | sign | 75 | 30,7 % | 0,0144 | 61,3 % |
| RSI:exit_>70 | ret | 75 | 20,0 % | 0,0571 | 81,3 % |
| RSI:exit_>70 | rv | 75 | 54,7 % | 0,119 | 81,3 % |
| RSI:exit_>70 | sign | 75 | 21,3 % | 0,0045 | 49,3 % |


## 7. Experiment D — Out-of-Sample-Validierung
„Nützlich“ = Clark-West-q (BH) < 0,05 **und** realisiertes ΔR²_OS > 0 für Benchmark + Indikator gegenüber Benchmark. „In beiden“ = Walk-Forward (Testjahre 2021–2024) und Holdout.


| Familie | Ziel | Vergleiche | CW sign. & ΔR²>0 (Walk-Forward) | Median ΔR²_OS WF (bp) | … im Holdout | Median ΔR²_OS Holdout (bp) | in beiden |
|---|---|---|---|---|---|---|---|
| ADX | absret | 75 | 24,0 % | -3,84 | 21,3 % | -1,97 | 10,7 % |
| ADX | ret | 75 | 20,0 % | -3,53 | 1,3 % | -1,38 | 0,0 % |
| ADX | rv | 75 | 32,0 % | -2,79 | 48,0 % | 0,634 | 20,0 % |
| ADX | sign | 75 | 34,7 % | -1,75 | 17,3 % | -2,64 | 10,7 % |
| ALL | absret | 75 | 41,3 % | -10,9 | 73,3 % | 8,27 | 38,7 % |
| ALL | ret | 75 | 2,7 % | -17,1 | 6,7 % | -11,5 | 0,0 % |
| ALL | rv | 75 | 60,0 % | 16,5 | 80,0 % | 34,6 | 52,0 % |
| ALL | sign | 75 | 38,7 % | -20,6 | 29,3 % | -12,6 | 16,0 % |
| BB | absret | 75 | 49,3 % | 0,373 | 56,0 % | 3,97 | 41,3 % |
| BB | ret | 75 | 8,0 % | -4,08 | 2,7 % | -1,56 | 0,0 % |
| BB | rv | 75 | 56,0 % | 3,45 | 64,0 % | 11,7 | 44,0 % |
| BB | sign | 75 | 42,7 % | -0,065 | 34,7 % | -1,2 | 22,7 % |
| EMA | absret | 75 | 42,7 % | -6,72 | 70,7 % | 9,61 | 37,3 % |
| EMA | ret | 75 | 32,0 % | -4,44 | 6,7 % | -1,83 | 2,7 % |
| EMA | rv | 75 | 72,0 % | 21,1 | 88,0 % | 27,9 | 68,0 % |
| EMA | sign | 75 | 37,3 % | -2,03 | 29,3 % | -0,789 | 18,7 % |
| MACD | absret | 75 | 13,3 % | -0,649 | 20,0 % | 0,127 | 2,7 % |
| MACD | ret | 75 | 10,7 % | -2,38 | 2,7 % | -1,61 | 0,0 % |
| MACD | rv | 75 | 37,3 % | -0,0111 | 57,3 % | 0,989 | 30,7 % |
| MACD | sign | 75 | 14,7 % | -2,58 | 18,7 % | -0,0586 | 9,3 % |
| RSI | absret | 75 | 41,3 % | -0,625 | 44,0 % | 3,33 | 30,7 % |
| RSI | ret | 75 | 20,0 % | -2,1 | 1,3 % | -1,59 | 0,0 % |
| RSI | rv | 75 | 58,7 % | 4,92 | 66,7 % | 8,95 | 41,3 % |
| RSI | sign | 75 | 53,3 % | 1,98 | 25,3 % | -0,821 | 20,0 % |


### Nützlich in beiden Segmenten: Anzahl je Zeitebene, Ziel und Familie (je Zelle max. 15 = 3 Assets × 5 Horizonte)

| timeframe | target | ADX | ALL | BB | EMA | MACD | RSI |
|---|---|---|---|---|---|---|---|
| 15m | absret | 2 | 13 | 12 | 10 | 0 | 5 |
| 15m | rv | 0 | 13 | 13 | 13 | 0 | 6 |
| 15m | sign | 2 | 5 | 7 | 8 | 4 | 7 |
| 1d | absret | 0 | 0 | 2 | 0 | 0 | 0 |
| 1d | rv | 0 | 0 | 2 | 0 | 2 | 2 |
| 1h | absret | 0 | 1 | 2 | 4 | 0 | 1 |
| 1h | rv | 0 | 2 | 2 | 10 | 6 | 0 |
| 1h | sign | 0 | 1 | 3 | 0 | 0 | 0 |
| 4h | absret | 5 | 1 | 2 | 2 | 0 | 4 |
| 4h | rv | 13 | 12 | 4 | 14 | 7 | 10 |
| 5m | absret | 1 | 14 | 13 | 12 | 2 | 13 |
| 5m | ret | 0 | 0 | 0 | 2 | 0 | 0 |
| 5m | rv | 2 | 12 | 12 | 14 | 8 | 13 |
| 5m | sign | 6 | 6 | 7 | 6 | 3 | 8 |


### Median R²_OS gegenüber B0 (Basispunkte) — Walk-Forward

| Modell (vs. B0) | absret | ret | rv | sign |
|---|---|---|---|---|
| BENCH | 1.054 | -4,39 | 4.157 | 21 |
| IND_ADX | 12,4 | -0,74 | 127 | 14,2 |
| IND_ALL | 155 | -18 | 739 | 14,7 |
| IND_BB | 90,7 | -2,29 | 330 | 21,5 |
| IND_EMA | 141 | -0,16 | 669 | 15,9 |
| IND_MACD | -0,49 | -1,21 | 4,09 | 9,46 |
| IND_RSI | 21,7 | 0,1 | 105 | 24 |
| RICH | 1.076 | -22,6 | 4.390 | -7,15 |


### Median R²_OS gegenüber B0 (Basispunkte) — Holdout

| Modell (vs. B0) | absret | ret | rv | sign |
|---|---|---|---|---|
| BENCH | 1.076 | -3,82 | 3.708 | -5,95 |
| IND_ADX | 47,4 | -0,53 | 186 | 3,42 |
| IND_ALL | 205 | -10,8 | 760 | -7,01 |
| IND_BB | 78,8 | -0,7 | 175 | 4,71 |
| IND_EMA | 193 | 0,75 | 747 | 7,89 |
| IND_MACD | 0,24 | 0,65 | 8,3 | 6,48 |
| IND_RSI | 35 | 0 | 105 | 10,9 |
| RICH | 1.104 | -43,6 | 3.927 | -59,5 |


### Kennzahlen

| Kennzahl | Wert |
|---|---|
| Richtung 5m/15m Holdout: median ΔR²_OS (bp) | 0,5363 |
| Richtung 5m/15m Holdout: median AUC Benchmark | 0,5267 |
| Richtung 5m/15m Holdout: median AUC Benchmark + Indikator | 0,5275 |
| Volatilität, nützlich in beiden: median ΔR²_OS Walk-Forward (bp) | 28,95 |
| Volatilität, nützlich in beiden: median ΔR²_OS Holdout (bp) | 26,33 |
| Walk-Forward-nützliche Vergleiche mit positivem ΔR² in allen Testjahren | 0,3259 |
| … mittlerer Anteil positiver Testjahre | 0,7694 |


### Alle in beiden Segmenten nützlichen Vergleiche

| asset | timeframe | target | horizon | comparison | delta_r2 | delta_r2_ci_lo | delta_r2_ci_hi | q_bh | delta_r2_hold | q_bh_hold | delta_r2_bp_by_fold |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 5m | absret | 1 | BENCH+RSI vs BENCH | 0,00212 | 0,00182 | 0,00243 | 9,14e-272 | 0,000776 | 2,43e-68 | 2021:+1.92;2022:+34.50;2023:+14.79;2024:+35.12 |
| BTCUSDT | 5m | absret | 1 | BENCH+BB vs BENCH | 0,00194 | 0,00147 | 0,0024 | 0 | 0,000443 | 4,94e-74 | 2021:-12.35;2022:+21.82;2023:+14.91;2024:+48.62 |
| BTCUSDT | 5m | absret | 1 | BENCH+ALL vs BENCH | 0,00295 | 0,00245 | 0,00345 | 0 | 0,000655 | 2,08e-93 | 2021:-7.32;2022:+40.41;2023:+17.76;2024:+66.96 |
| BTCUSDT | 5m | absret | 3 | BENCH+EMA vs BENCH | 0,00246 | 0,00213 | 0,00279 | 1,13e-183 | 0,000961 | 4,24e-43 | 2021:+22.88;2022:+25.84;2023:+16.53;2024:+35.30 |
| BTCUSDT | 5m | absret | 3 | BENCH+RSI vs BENCH | 0,00181 | 0,00149 | 0,00212 | 1,11e-155 | 0,00113 | 6,06e-57 | 2021:+1.88;2022:+19.18;2023:+18.63;2024:+31.56 |
| BTCUSDT | 5m | absret | 3 | BENCH+MACD vs BENCH | 2,29e-06 | -4,42e-05 | 4,87e-05 | 0,0117 | 6,71e-05 | 0,000223 | 2021:+1.39;2022:+0.18;2023:-1.36;2024:+0.35 |
| BTCUSDT | 5m | absret | 3 | BENCH+BB vs BENCH | 0,00146 | 0,0011 | 0,00181 | 1,8e-150 | 0,000942 | 1,72e-53 | 2021:-3.48;2022:+19.59;2023:+15.20;2024:+25.78 |
| BTCUSDT | 5m | absret | 3 | BENCH+ALL vs BENCH | 0,0038 | 0,00333 | 0,00427 | 0 | 0,00166 | 7,72e-88 | 2021:+18.64;2022:+43.56;2023:+33.59;2024:+56.47 |
| BTCUSDT | 5m | absret | 5 | BENCH+EMA vs BENCH | 0,00197 | 0,00161 | 0,00233 | 1,07e-120 | 0,000907 | 3,86e-32 | 2021:+17.81;2022:+17.32;2023:+16.99;2024:+27.46 |
| BTCUSDT | 5m | absret | 5 | BENCH+RSI vs BENCH | 0,0012 | 0,000909 | 0,00149 | 1,56e-83 | 0,00113 | 3,68e-41 | 2021:-0.82;2022:+11.79;2023:+15.55;2024:+20.21 |
| BTCUSDT | 5m | absret | 5 | BENCH+BB vs BENCH | 0,000928 | 0,000627 | 0,00123 | 6,7e-81 | 0,000451 | 1,46e-25 | 2021:-1.13;2022:+11.48;2023:+9.16;2024:+17.26 |
| BTCUSDT | 5m | absret | 5 | BENCH+ALL vs BENCH | 0,0032 | 0,00273 | 0,00367 | 1,09e-212 | 0,00126 | 8,52e-55 | 2021:+22.30;2022:+32.57;2023:+31.94;2024:+40.95 |
| BTCUSDT | 5m | absret | 10 | BENCH+EMA vs BENCH | 0,00137 | 0,000961 | 0,00178 | 9,29e-60 | 0,000489 | 8,89e-15 | 2021:+5.69;2022:+15.97;2023:+18.59;2024:+12.99 |
| BTCUSDT | 5m | absret | 10 | BENCH+RSI vs BENCH | 0,000583 | 0,000343 | 0,000823 | 9,46e-30 | 0,000773 | 7,72e-19 | 2021:-1.83;2022:+9.10;2023:+5.62;2024:+10.11 |
| BTCUSDT | 5m | absret | 10 | BENCH+BB vs BENCH | 0,000674 | 0,000449 | 0,000899 | 2,19e-48 | 0,000558 | 9,14e-20 | 2021:-1.61;2022:+7.93;2023:+7.19;2024:+12.98 |
| BTCUSDT | 5m | absret | 10 | BENCH+ALL vs BENCH | 0,00303 | 0,00247 | 0,0036 | 8,78e-135 | 0,000811 | 2,88e-29 | 2021:+21.74;2022:+32.29;2023:+31.73;2024:+34.72 |
| BTCUSDT | 5m | absret | 20 | BENCH+EMA vs BENCH | 0,000584 | 0,000148 | 0,00102 | 1,04e-20 | 0,000309 | 4,51e-07 | 2021:-11.81;2022:+9.03;2023:+15.48;2024:+7.15 |
| BTCUSDT | 5m | absret | 20 | BENCH+RSI vs BENCH | 0,000109 | -0,000127 | 0,000345 | 4,63e-09 | 0,000398 | 3,03e-08 | 2021:-4.53;2022:+5.59;2023:+0.56;2024:+2.49 |
| BTCUSDT | 5m | absret | 20 | BENCH+BB vs BENCH | 0,000375 | 0,000142 | 0,000608 | 2,13e-27 | 0,000352 | 1,54e-12 | 2021:+0.79;2022:+3.68;2023:+2.84;2024:+7.95 |
| BTCUSDT | 5m | absret | 20 | BENCH+ALL vs BENCH | 0,00258 | 0,00176 | 0,0034 | 2,62e-74 | 0,000679 | 2,91e-18 | 2021:+15.44;2022:+18.65;2023:+34.79;2024:+31.88 |
| ETHUSDT | 5m | absret | 1 | BENCH+EMA vs BENCH | 0,00169 | 0,00138 | 0,00199 | 7,55e-175 | 0,00264 | 2,4e-125 | 2021:+1.76;2022:+26.85;2023:+4.26;2024:+43.90 |
| ETHUSDT | 5m | absret | 1 | BENCH+RSI vs BENCH | 0,000852 | 0,000499 | 0,00121 | 6,81e-177 | 0,0023 | 3,58e-133 | 2021:-24.39;2022:+10.33;2023:+13.01;2024:+32.41 |
| ETHUSDT | 5m | absret | 3 | BENCH+EMA vs BENCH | 0,00182 | 0,00148 | 0,00216 | 2,72e-153 | 0,0023 | 9,1e-87 | 2021:+14.51;2022:+17.28;2023:+14.81;2024:+27.70 |
| ETHUSDT | 5m | absret | 3 | BENCH+RSI vs BENCH | 0,000477 | 0,000128 | 0,000826 | 7,5e-95 | 0,00119 | 1,52e-55 | 2021:-15.54;2022:-0.09;2023:+10.94;2024:+20.48 |
| ETHUSDT | 5m | absret | 3 | BENCH+MACD vs BENCH | 3,45e-05 | -1,08e-05 | 7,97e-05 | 0,000185 | 7,19e-05 | 0,000366 | 2021:+0.79;2022:+0.80;2023:-0.52;2024:+0.71 |
| ETHUSDT | 5m | absret | 3 | BENCH+ALL vs BENCH | 0,00172 | 0,00122 | 0,00223 | 2,04e-221 | 0,00302 | 7,78e-127 | 2021:-6.18;2022:+1.12;2023:+24.78;2024:+45.63 |
| ETHUSDT | 5m | absret | 5 | BENCH+EMA vs BENCH | 0,00148 | 0,00109 | 0,00186 | 1,36e-101 | 0,00142 | 3,49e-47 | 2021:+18.95;2022:+10.57;2023:+10.14;2024:+21.79 |
| ETHUSDT | 5m | absret | 5 | BENCH+RSI vs BENCH | 0,000324 | -1,08e-05 | 0,000658 | 5,06e-57 | 0,00107 | 2,8e-38 | 2021:-8.06;2022:-4.10;2023:+6.84;2024:+16.78 |
| ETHUSDT | 5m | absret | 5 | BENCH+BB vs BENCH | 0,000176 | -0,00015 | 0,000502 | 5,92e-48 | 0,00067 | 1,77e-29 | 2021:-9.06;2022:-6.88;2023:+6.31;2024:+14.81 |
| ETHUSDT | 5m | absret | 5 | BENCH+ALL vs BENCH | 0,00238 | 0,00187 | 0,00289 | 1,84e-181 | 0,00205 | 5,23e-75 | 2021:+17.02;2022:+6.34;2023:+26.66;2024:+44.38 |
| ETHUSDT | 5m | absret | 10 | BENCH+EMA vs BENCH | 0,00084 | 0,000403 | 0,00128 | 7,47e-48 | 0,000599 | 1,26e-17 | 2021:+3.24;2022:+11.79;2023:+6.69;2024:+12.33 |
| ETHUSDT | 5m | absret | 10 | BENCH+RSI vs BENCH | 0,000105 | -0,000174 | 0,000385 | 1,86e-20 | 0,000576 | 7,01e-15 | 2021:-5.25;2022:-2.68;2023:+1.92;2024:+9.81 |
| ETHUSDT | 5m | absret | 10 | BENCH+BB vs BENCH | 0,00033 | 0,000109 | 0,000552 | 5,05e-25 | 0,000522 | 5,24e-17 | 2021:-2.18;2022:+1.63;2023:+3.55;2024:+10.01 |
| ETHUSDT | 5m | absret | 10 | BENCH+ALL vs BENCH | 0,00283 | 0,00226 | 0,00341 | 3,8e-128 | 0,000807 | 9,7e-30 | 2021:+17.73;2022:+19.41;2023:+35.50;2024:+37.59 |
| ETHUSDT | 5m | absret | 20 | BENCH+BB vs BENCH | 3,73e-05 | -0,000202 | 0,000277 | 4,51e-08 | 0,000428 | 1,29e-10 | 2021:+1.97;2022:-0.02;2023:-0.92;2024:+1.12 |
| ETHUSDT | 5m | absret | 20 | BENCH+ALL vs BENCH | 0,00248 | 0,00168 | 0,00327 | 2,31e-69 | 0,000431 | 2,87e-15 | 2021:+13.25;2022:+16.19;2023:+43.41;2024:+17.47 |
| SOLUSDT | 5m | absret | 1 | BENCH+EMA vs BENCH | 0,000385 | 0,000269 | 0,0005 | 4,71e-46 | 0,00171 | 4,73e-97 | 2021:+17.67;2022:-1.00;2023:+0.19;2024:+29.01 |
| SOLUSDT | 5m | absret | 1 | BENCH+RSI vs BENCH | 0,000831 | 0,000714 | 0,000947 | 2,09e-117 | 0,00108 | 3,21e-59 | 2021:-4.30;2022:+9.06;2023:+8.46;2024:+12.89 |
| SOLUSDT | 5m | absret | 1 | BENCH+BB vs BENCH | 0,0013 | 0,00114 | 0,00146 | 7,12e-144 | 0,00139 | 1,45e-68 | 2021:+5.12;2022:+10.71;2023:+10.21;2024:+39.06 |
| SOLUSDT | 5m | absret | 1 | BENCH+ALL vs BENCH | 0,00204 | 0,00183 | 0,00224 | 1,13e-222 | 0,00104 | 7,64e-68 | 2021:+29.76;2022:+11.08;2023:+13.91;2024:+76.31 |
| SOLUSDT | 5m | absret | 3 | BENCH+EMA vs BENCH | 0,000674 | 0,000506 | 0,000843 | 1,17e-66 | 0,00121 | 7,66e-52 | 2021:+29.42;2022:+1.76;2023:+2.97;2024:+22.15 |
| SOLUSDT | 5m | absret | 3 | BENCH+RSI vs BENCH | 0,000791 | 0,000657 | 0,000925 | 3,13e-95 | 0,000666 | 5,71e-34 | 2021:+2.20;2022:+9.16;2023:+7.21;2024:+11.43 |
| SOLUSDT | 5m | absret | 3 | BENCH+BB vs BENCH | 0,000802 | 0,000648 | 0,000955 | 9,1e-77 | 0,000667 | 5,43e-31 | 2021:+5.09;2022:+8.35;2023:+5.83;2024:+18.88 |
| SOLUSDT | 5m | absret | 3 | BENCH+ALL vs BENCH | 0,0017 | 0,00148 | 0,00193 | 4,15e-167 | 0,00062 | 2,47e-45 | 2021:+23.06;2022:+9.27;2023:+13.64;2024:+50.19 |
| SOLUSDT | 5m | absret | 5 | BENCH+EMA vs BENCH | 0,000619 | 0,000425 | 0,000812 | 1,81e-49 | 0,000857 | 1,35e-30 | 2021:+29.14;2022:+2.47;2023:+1.25;2024:+21.33 |
| SOLUSDT | 5m | absret | 5 | BENCH+RSI vs BENCH | 0,000669 | 0,000523 | 0,000815 | 3,5e-69 | 0,000333 | 7,43e-18 | 2021:+3.44;2022:+7.18;2023:+6.90;2024:+6.80 |
| SOLUSDT | 5m | absret | 5 | BENCH+BB vs BENCH | 0,000644 | 0,000498 | 0,00079 | 3,67e-56 | 0,000243 | 8,38e-15 | 2021:+6.68;2022:+5.49;2023:+5.48;2024:+13.07 |
| SOLUSDT | 5m | absret | 5 | BENCH+ALL vs BENCH | 0,00136 | 0,00112 | 0,00161 | 8,6e-113 | 0,000559 | 2,36e-34 | 2021:+18.31;2022:+5.43;2023:+11.30;2024:+42.67 |
| SOLUSDT | 5m | absret | 10 | BENCH+EMA vs BENCH | 0,00022 | 4,24e-06 | 0,000435 | 5,55e-18 | 0,000151 | 2,48e-07 | 2021:+11.88;2022:-0.44;2023:+0.65;2024:+6.92 |
| SOLUSDT | 5m | absret | 10 | BENCH+RSI vs BENCH | 0,000353 | 0,000212 | 0,000493 | 6,42e-29 | 0,000155 | 1,01e-07 | 2021:+2.10;2022:+3.25;2023:+3.61;2024:+4.94 |
| SOLUSDT | 5m | absret | 10 | BENCH+BB vs BENCH | 0,000203 | 6,34e-05 | 0,000342 | 1,42e-14 | 0,000153 | 1,41e-06 | 2021:-0.48;2022:+2.05;2023:+1.99;2024:+4.03 |
| SOLUSDT | 5m | absret | 10 | BENCH+ALL vs BENCH | 0,000813 | 0,000526 | 0,0011 | 8,73e-51 | 0,00027 | 1,84e-16 | 2021:+1.59;2022:+1.99;2023:+8.86;2024:+24.66 |
| SOLUSDT | 5m | absret | 20 | BENCH+BB vs BENCH | 5,42e-05 | -5,19e-05 | 0,00016 | 0,000163 | 0,000184 | 5,14e-06 | 2021:-1.47;2022:+1.05;2023:+0.40;2024:+1.48 |
| SOLUSDT | 5m | absret | 20 | BENCH+ADX vs BENCH | 0,00021 | 6,39e-05 | 0,000356 | 1,29e-08 | 0,000261 | 0,000133 | 2021:-9.00;2022:+0.13;2023:+3.63;2024:+10.14 |
| SOLUSDT | 5m | absret | 20 | BENCH+ALL vs BENCH | 0,000749 | 0,000402 | 0,0011 | 8,63e-33 | 0,000415 | 2,11e-11 | 2021:-9.78;2022:+2.82;2023:+11.40;2024:+18.61 |
| BTCUSDT | 5m | ret | 10 | BENCH+EMA vs BENCH | 0,000127 | -0,000112 | 0,000367 | 0,000908 | 0,000136 | 0,0272 | 2021:+0.95;2022:+1.38;2023:+1.07;2024:+1.69 |
| SOLUSDT | 5m | ret | 1 | BENCH+EMA vs BENCH | 1,41e-05 | -5,56e-05 | 8,38e-05 | 0,00133 | 3,87e-05 | 0,0107 | 2021:-0.71;2022:-1.26;2023:+0.62;2024:+1.87 |
| BTCUSDT | 5m | rv | 1 | BENCH+RSI vs BENCH | 0,00164 | 0,00135 | 0,00193 | 6,08e-229 | 0,000519 | 7,53e-54 | 2021:-3.94;2022:+35.15;2023:+9.43;2024:+27.82 |
| BTCUSDT | 5m | rv | 3 | BENCH+EMA vs BENCH | 0,00548 | 0,00505 | 0,00591 | 0 | 0,00247 | 4,01e-103 | 2021:+62.90;2022:+59.28;2023:+28.37;2024:+93.09 |
| BTCUSDT | 5m | rv | 3 | BENCH+RSI vs BENCH | 0,00374 | 0,00331 | 0,00417 | 0 | 0,0025 | 8,38e-141 | 2021:+6.83;2022:+36.57;2023:+31.67;2024:+78.79 |
| BTCUSDT | 5m | rv | 3 | BENCH+MACD vs BENCH | 3,96e-06 | -5,31e-05 | 6,11e-05 | 0,000979 | 9,01e-05 | 7,01e-06 | 2021:+2.39;2022:+0.27;2023:-1.55;2024:+0.61 |
| BTCUSDT | 5m | rv | 3 | BENCH+BB vs BENCH | 0,00391 | 0,0034 | 0,00442 | 0 | 0,00253 | 4,67e-153 | 2021:-12.65;2022:+38.92;2023:+37.36;2024:+92.18 |
| BTCUSDT | 5m | rv | 3 | BENCH+ALL vs BENCH | 0,00848 | 0,00784 | 0,00912 | 0 | 0,0041 | 1,67e-217 | 2021:+33.87;2022:+88.89;2023:+69.79;2024:+157.60 |
| BTCUSDT | 5m | rv | 5 | BENCH+EMA vs BENCH | 0,00567 | 0,00518 | 0,00617 | 0 | 0,00279 | 4,05e-106 | 2021:+65.21;2022:+56.89;2023:+33.47;2024:+97.61 |
| BTCUSDT | 5m | rv | 5 | BENCH+RSI vs BENCH | 0,00322 | 0,00278 | 0,00365 | 2,3e-263 | 0,00254 | 4,2e-125 | 2021:+4.46;2022:+28.16;2023:+28.11;2024:+72.68 |
| BTCUSDT | 5m | rv | 5 | BENCH+BB vs BENCH | 0,00343 | 0,00295 | 0,00391 | 0 | 0,00259 | 3,6e-141 | 2021:-11.00;2022:+33.21;2023:+31.28;2024:+86.05 |
| BTCUSDT | 5m | rv | 5 | BENCH+ALL vs BENCH | 0,00858 | 0,0079 | 0,00926 | 0 | 0,00435 | 1,09e-203 | 2021:+39.87;2022:+86.52;2023:+72.20;2024:+157.98 |
| BTCUSDT | 5m | rv | 10 | BENCH+EMA vs BENCH | 0,00436 | 0,00379 | 0,00493 | 7,17e-214 | 0,0019 | 1,11e-63 | 2021:+49.15;2022:+43.20;2023:+27.41;2024:+75.44 |
| BTCUSDT | 5m | rv | 10 | BENCH+RSI vs BENCH | 0,00174 | 0,00136 | 0,00213 | 1,81e-123 | 0,00185 | 4,1e-71 | 2021:-0.26;2022:+13.69;2023:+15.01;2024:+44.46 |
| BTCUSDT | 5m | rv | 10 | BENCH+MACD vs BENCH | 1,09e-05 | -5,98e-05 | 8,15e-05 | 0,00192 | 6,98e-05 | 0,000915 | 2021:-0.40;2022:+0.52;2023:-0.65;2024:+1.77 |
| BTCUSDT | 5m | rv | 10 | BENCH+BB vs BENCH | 0,00204 | 0,00165 | 0,00243 | 8,5e-172 | 0,0017 | 1,32e-78 | 2021:-3.20;2022:+18.42;2023:+16.57;2024:+54.07 |
| BTCUSDT | 5m | rv | 10 | BENCH+ALL vs BENCH | 0,0069 | 0,00618 | 0,00762 | 0 | 0,00285 | 1,94e-115 | 2021:+35.96;2022:+71.50;2023:+59.58;2024:+118.08 |
| BTCUSDT | 5m | rv | 20 | BENCH+EMA vs BENCH | 0,00238 | 0,00179 | 0,00298 | 1,94e-98 | 0,000858 | 3,75e-27 | 2021:+23.53;2022:+20.13;2023:+17.77;2024:+43.07 |
| BTCUSDT | 5m | rv | 20 | BENCH+RSI vs BENCH | 0,000451 | 0,000164 | 0,000738 | 9,26e-35 | 0,000931 | 1,28e-29 | 2021:-2.85;2022:+3.32;2023:+2.75;2024:+16.95 |
| BTCUSDT | 5m | rv | 20 | BENCH+BB vs BENCH | 0,000715 | 0,000467 | 0,000963 | 1,41e-69 | 0,000908 | 1,14e-47 | 2021:-2.47;2022:+3.29;2023:+5.19;2024:+25.61 |
| BTCUSDT | 5m | rv | 20 | BENCH+ALL vs BENCH | 0,00463 | 0,00382 | 0,00544 | 5,28e-193 | 0,00144 | 5,45e-52 | 2021:+12.29;2022:+45.43;2023:+50.31;2024:+69.04 |
| ETHUSDT | 5m | rv | 1 | BENCH+EMA vs BENCH | 0,00105 | 0,000757 | 0,00134 | 4,42e-134 | 0,0022 | 5,79e-108 | 2021:-18.06;2022:+20.08;2023:+5.89;2024:+37.96 |
| ETHUSDT | 5m | rv | 1 | BENCH+RSI vs BENCH | 0,000297 | -4,1e-05 | 0,000636 | 5,25e-133 | 0,0019 | 3,28e-119 | 2021:-37.95;2022:+6.98;2023:+10.09;2024:+25.87 |
| ETHUSDT | 5m | rv | 3 | BENCH+EMA vs BENCH | 0,00448 | 0,00402 | 0,00494 | 4,73e-288 | 0,00532 | 2,74e-166 | 2021:+63.66;2022:+61.47;2023:+10.50;2024:+85.91 |
| ETHUSDT | 5m | rv | 3 | BENCH+RSI vs BENCH | 0,00177 | 0,0013 | 0,00224 | 2,76e-256 | 0,00328 | 2,9e-143 | 2021:-4.37;2022:+7.64;2023:+14.17;2024:+58.94 |
| ETHUSDT | 5m | rv | 3 | BENCH+MACD vs BENCH | 5,86e-05 | -5,75e-06 | 0,000123 | 9,91e-08 | 0,000174 | 1,58e-08 | 2021:+3.07;2022:+1.37;2023:-1.09;2024:+1.07 |
| ETHUSDT | 5m | rv | 3 | BENCH+BB vs BENCH | 0,00171 | 0,0012 | 0,00221 | 2,69e-309 | 0,00382 | 8,63e-185 | 2021:-10.65;2022:-0.48;2023:+18.12;2024:+61.71 |
| ETHUSDT | 5m | rv | 3 | BENCH+ALL vs BENCH | 0,00629 | 0,00566 | 0,00692 | 0 | 0,00816 | 0 | 2021:+30.38;2022:+58.87;2023:+47.65;2024:+134.67 |
| ETHUSDT | 5m | rv | 5 | BENCH+EMA vs BENCH | 0,00439 | 0,00387 | 0,00491 | 1,64e-249 | 0,00498 | 1,52e-137 | 2021:+73.70;2022:+59.14;2023:+10.44;2024:+81.67 |
| ETHUSDT | 5m | rv | 5 | BENCH+RSI vs BENCH | 0,00128 | 0,000811 | 0,00175 | 4,93e-194 | 0,0027 | 1,63e-104 | 2021:+2.76;2022:-2.87;2023:+9.01;2024:+49.61 |
| ETHUSDT | 5m | rv | 5 | BENCH+MACD vs BENCH | 7,56e-05 | 6,87e-06 | 0,000144 | 4,19e-08 | 0,000194 | 4,48e-08 | 2021:+2.95;2022:+1.93;2023:-0.94;2024:+1.56 |
| ETHUSDT | 5m | rv | 5 | BENCH+BB vs BENCH | 0,00147 | 0,00102 | 0,00192 | 4,62e-232 | 0,00324 | 9,3e-144 | 2021:-1.04;2022:-3.41;2023:+14.43;2024:+50.66 |
| ETHUSDT | 5m | rv | 5 | BENCH+ALL vs BENCH | 0,00669 | 0,00604 | 0,00733 | 0 | 0,00771 | 5,51e-258 | 2021:+49.21;2022:+63.89;2023:+49.36;2024:+131.24 |
| ETHUSDT | 5m | rv | 10 | BENCH+EMA vs BENCH | 0,00271 | 0,00215 | 0,00327 | 2,68e-145 | 0,0029 | 1,79e-70 | 2021:+63.10;2022:+35.63;2023:+0.71;2024:+56.01 |
| ETHUSDT | 5m | rv | 10 | BENCH+RSI vs BENCH | 1,16e-05 | -0,000423 | 0,000446 | 1,31e-74 | 0,00118 | 1,78e-41 | 2021:+1.20;2022:-19.86;2023:-1.57;2024:+25.70 |
| ETHUSDT | 5m | rv | 10 | BENCH+MACD vs BENCH | 8,66e-05 | 2,36e-05 | 0,00015 | 1,13e-07 | 0,00012 | 0,000111 | 2021:+2.01;2022:+2.10;2023:-0.43;2024:+1.98 |
| ETHUSDT | 5m | rv | 10 | BENCH+BB vs BENCH | 0,000503 | 0,000135 | 0,000871 | 3e-100 | 0,00152 | 2,53e-66 | 2021:-0.39;2022:-10.78;2023:+5.36;2024:+26.57 |
| ETHUSDT | 5m | rv | 10 | BENCH+ADX vs BENCH | 0,000308 | 0,000208 | 0,000408 | 1,88e-18 | 2,38e-05 | 0,00392 | 2021:-1.98;2022:-1.51;2023:+5.27;2024:+6.91 |
| ETHUSDT | 5m | rv | 10 | BENCH+ALL vs BENCH | 0,00542 | 0,00475 | 0,00608 | 0 | 0,00495 | 1,46e-134 | 2021:+48.92;2022:+48.29;2023:+41.42;2024:+100.06 |
| ETHUSDT | 5m | rv | 20 | BENCH+EMA vs BENCH | 0,000707 | 0,000106 | 0,00131 | 1,34e-53 | 0,00103 | 2,07e-25 | 2021:+45.24;2022:+6.65;2023:-9.70;2024:+21.37 |
| ETHUSDT | 5m | rv | 20 | BENCH+MACD vs BENCH | 8,49e-05 | 3,53e-05 | 0,000134 | 2,55e-09 | 1,51e-05 | 0,0334 | 2021:+2.25;2022:+1.31;2023:-0.01;2024:+1.56 |
| ETHUSDT | 5m | rv | 20 | BENCH+ADX vs BENCH | 0,00142 | 0,00116 | 0,00168 | 1,02e-45 | 0,000472 | 9,42e-07 | 2021:-6.62;2022:+11.60;2023:+19.61;2024:+20.00 |
| ETHUSDT | 5m | rv | 20 | BENCH+ALL vs BENCH | 0,00421 | 0,00349 | 0,00493 | 7,15e-181 | 0,00283 | 1,68e-56 | 2021:+38.56;2022:+33.13;2023:+38.71;2024:+64.76 |
| SOLUSDT | 5m | rv | 1 | BENCH+EMA vs BENCH | 0,000102 | 1,36e-05 | 0,000191 | 3,24e-15 | 0,00111 | 1,99e-56 | 2021:+3.62;2022:-1.75;2023:-0.71;2024:+19.67 |
| SOLUSDT | 5m | rv | 1 | BENCH+RSI vs BENCH | 0,000492 | 0,000406 | 0,000579 | 1,37e-73 | 0,000763 | 7,43e-42 | 2021:-11.01;2022:+5.27;2023:+5.87;2024:+5.88 |
| SOLUSDT | 5m | rv | 1 | BENCH+BB vs BENCH | 0,00096 | 0,00083 | 0,00109 | 1,84e-109 | 0,00117 | 1,06e-54 | 2021:+0.46;2022:+6.98;2023:+7.84;2024:+33.48 |
| SOLUSDT | 5m | rv | 3 | BENCH+EMA vs BENCH | 0,00385 | 0,00339 | 0,0043 | 1,05e-177 | 0,00342 | 2,1e-128 | 2021:+111.48;2022:+20.09;2023:+21.46;2024:+80.46 |
| SOLUSDT | 5m | rv | 3 | BENCH+RSI vs BENCH | 0,00281 | 0,00252 | 0,0031 | 3,03e-278 | 0,00258 | 2,99e-139 | 2021:+42.28;2022:+22.81;2023:+20.59;2024:+56.26 |
| SOLUSDT | 5m | rv | 3 | BENCH+MACD vs BENCH | 5,46e-06 | -5,1e-05 | 6,19e-05 | 0,0146 | 6,33e-05 | 0,0002 | 2021:+0.48;2022:+0.69;2023:-0.64;2024:+0.13 |
| SOLUSDT | 5m | rv | 3 | BENCH+BB vs BENCH | 0,00295 | 0,00256 | 0,00334 | 7,68e-196 | 0,002 | 7,8e-120 | 2021:+44.98;2022:+22.83;2023:+21.08;2024:+63.36 |
| SOLUSDT | 5m | rv | 3 | BENCH+ALL vs BENCH | 0,00552 | 0,00499 | 0,00605 | 0 | 0,00493 | 6e-226 | 2021:+117.18;2022:+34.96;2023:+37.84;2024:+115.16 |
| SOLUSDT | 5m | rv | 5 | BENCH+EMA vs BENCH | 0,00699 | 0,00642 | 0,00755 | 0 | 0,00239 | 1,61e-73 | 2021:+135.95;2022:+50.99;2023:+50.70;2024:+72.78 |
| SOLUSDT | 5m | rv | 5 | BENCH+RSI vs BENCH | 0,0043 | 0,00385 | 0,00474 | 0 | 0,002 | 4,96e-106 | 2021:+56.40;2022:+35.46;2023:+37.10;2024:+53.27 |
| SOLUSDT | 5m | rv | 5 | BENCH+MACD vs BENCH | 4,38e-05 | -2,07e-05 | 0,000108 | 2,03e-05 | 6,68e-05 | 0,000187 | 2021:+1.73;2022:+0.93;2023:-1.10;2024:+0.82 |
| SOLUSDT | 5m | rv | 5 | BENCH+BB vs BENCH | 0,00431 | 0,00382 | 0,0048 | 8,15e-260 | 0,00147 | 2,43e-91 | 2021:+53.63;2022:+36.86;2023:+38.08;2024:+52.42 |
| SOLUSDT | 5m | rv | 5 | BENCH+ALL vs BENCH | 0,00891 | 0,00825 | 0,00958 | 0 | 0,00401 | 1,25e-158 | 2021:+139.06;2022:+67.95;2023:+77.01;2024:+99.92 |
| SOLUSDT | 5m | rv | 10 | BENCH+EMA vs BENCH | 0,00607 | 0,00539 | 0,00675 | 4,68e-224 | 0,00116 | 1,08e-37 | 2021:+125.71;2022:+50.49;2023:+37.95;2024:+54.37 |
| SOLUSDT | 5m | rv | 10 | BENCH+RSI vs BENCH | 0,00339 | 0,00291 | 0,00388 | 1,04e-198 | 0,000981 | 1,21e-52 | 2021:+58.43;2022:+26.14;2023:+25.74;2024:+36.91 |
| SOLUSDT | 5m | rv | 10 | BENCH+BB vs BENCH | 0,00308 | 0,00264 | 0,00352 | 1,45e-180 | 0,000693 | 9,89e-43 | 2021:+40.91;2022:+25.87;2023:+26.61;2024:+35.82 |
| SOLUSDT | 5m | rv | 10 | BENCH+ALL vs BENCH | 0,00748 | 0,00671 | 0,00825 | 0 | 0,00263 | 9,66e-89 | 2021:+126.30;2022:+59.08;2023:+61.14;2024:+74.47 |
| SOLUSDT | 5m | rv | 20 | BENCH+EMA vs BENCH | 0,00349 | 0,00279 | 0,00419 | 8,27e-113 | 0,000155 | 5,08e-14 | 2021:+81.04;2022:+28.71;2023:+20.29;2024:+29.23 |
| SOLUSDT | 5m | rv | 20 | BENCH+BB vs BENCH | 0,00158 | 0,00121 | 0,00196 | 2,65e-76 | 5,29e-05 | 1,39e-13 | 2021:+25.43;2022:+12.55;2023:+13.32;2024:+16.87 |
| SOLUSDT | 5m | rv | 20 | BENCH+ALL vs BENCH | 0,00454 | 0,00377 | 0,00531 | 8,83e-162 | 0,00174 | 3,14e-48 | 2021:+77.27;2022:+34.75;2023:+40.62;2024:+42.71 |
| BTCUSDT | 5m | sign | 1 | BENCH+MACD vs BENCH | 8,08e-05 | 3,35e-05 | 0,000128 | 6,94e-09 | 4,38e-05 | 0,00311 | 2021:+0.77;2022:+0.93;2023:+1.29;2024:+0.25 |
| BTCUSDT | 5m | sign | 1 | BENCH+BB vs BENCH | 0,000407 | 0,000303 | 0,000511 | 1,57e-39 | 2,26e-05 | 3,27e-05 | 2021:+3.06;2022:+8.17;2023:+3.12;2024:+1.94 |
| BTCUSDT | 5m | sign | 3 | BENCH+ADX vs BENCH | 0,000202 | 0,000112 | 0,000293 | 1,38e-12 | 3,04e-05 | 0,0108 | 2021:+0.39;2022:+3.00;2023:+3.97;2024:+0.74 |
| BTCUSDT | 5m | sign | 20 | BENCH+EMA vs BENCH | 0,00101 | 0,000478 | 0,00155 | 5,04e-23 | 0,000343 | 2,42e-06 | 2021:-3.14;2022:+23.90;2023:+17.93;2024:+1.87 |
| BTCUSDT | 5m | sign | 20 | BENCH+RSI vs BENCH | 0,00023 | -0,000477 | 0,000936 | 6,55e-22 | 3,7e-06 | 5,78e-07 | 2021:-13.59;2022:+23.05;2023:+5.96;2024:-6.27 |
| BTCUSDT | 5m | sign | 20 | BENCH+BB vs BENCH | 0,000113 | -0,00064 | 0,000866 | 5,83e-21 | 0,000529 | 7,91e-10 | 2021:-14.83;2022:+23.03;2023:-1.73;2024:-1.99 |
| BTCUSDT | 5m | sign | 20 | BENCH+ALL vs BENCH | 0,000351 | -0,000701 | 0,0014 | 3,16e-26 | 0,000794 | 1,34e-11 | 2021:-25.15;2022:+33.76;2023:+18.08;2024:-12.71 |
| ETHUSDT | 5m | sign | 1 | BENCH+EMA vs BENCH | 0,000109 | 1,56e-05 | 0,000203 | 3,77e-13 | 0,000224 | 2,78e-11 | 2021:+2.08;2022:+2.48;2023:+0.25;2024:-0.42 |
| ETHUSDT | 5m | sign | 1 | BENCH+RSI vs BENCH | 0,000425 | 0,000324 | 0,000527 | 3,43e-42 | 0,000486 | 2,3e-23 | 2021:+3.19;2022:+7.79;2023:+4.36;2024:+1.67 |
| ETHUSDT | 5m | sign | 1 | BENCH+MACD vs BENCH | 1,46e-05 | -9,48e-06 | 3,86e-05 | 0,0125 | 8,49e-05 | 9,66e-07 | 2021:+0.02;2022:-0.35;2023:+0.82;2024:+0.09 |
| ETHUSDT | 5m | sign | 1 | BENCH+BB vs BENCH | 0,000157 | 7,84e-05 | 0,000235 | 8,09e-16 | 0,000242 | 3,64e-12 | 2021:+0.59;2022:+1.66;2023:+3.20;2024:+0.82 |
| ETHUSDT | 5m | sign | 1 | BENCH+ADX vs BENCH | 1,05e-05 | -4,44e-05 | 6,53e-05 | 0,001 | 4,44e-05 | 0,00266 | 2021:+0.68;2022:-2.03;2023:+1.39;2024:+0.38 |
| ETHUSDT | 5m | sign | 1 | BENCH+ALL vs BENCH | 0,000195 | 3,36e-05 | 0,000355 | 3,81e-28 | 0,000403 | 7,06e-20 | 2021:+1.68;2022:+5.98;2023:-0.09;2024:+0.21 |
| ETHUSDT | 5m | sign | 3 | BENCH+EMA vs BENCH | 0,000138 | -3,48e-05 | 0,000311 | 5,37e-12 | 0,000258 | 2,09e-08 | 2021:+0.26;2022:+6.35;2023:-0.36;2024:-0.72 |
| ETHUSDT | 5m | sign | 3 | BENCH+RSI vs BENCH | 0,000824 | 0,000621 | 0,00103 | 3,06e-48 | 0,000665 | 2,24e-19 | 2021:+5.01;2022:+15.55;2023:+8.88;2024:+3.54 |
| ETHUSDT | 5m | sign | 3 | BENCH+BB vs BENCH | 0,00044 | 0,000296 | 0,000584 | 4,7e-27 | 0,00035 | 1,19e-10 | 2021:+1.49;2022:+7.07;2023:+6.62;2024:+2.40 |
| ETHUSDT | 5m | sign | 3 | BENCH+ADX vs BENCH | 0,000266 | 0,000158 | 0,000375 | 4,19e-16 | 0,000212 | 1,01e-06 | 2021:+1.37;2022:+2.34;2023:+5.16;2024:+1.78 |
| ETHUSDT | 5m | sign | 3 | BENCH+ALL vs BENCH | 0,000766 | 0,000498 | 0,00103 | 2,21e-45 | 0,000514 | 7,39e-17 | 2021:+5.80;2022:+16.97;2023:+8.17;2024:-0.26 |
| ETHUSDT | 5m | sign | 5 | BENCH+EMA vs BENCH | 7,13e-05 | -0,00018 | 0,000322 | 1,66e-10 | 0,000227 | 1,14e-06 | 2021:-2.26;2022:+5.29;2023:+1.98;2024:-2.15 |
| ETHUSDT | 5m | sign | 5 | BENCH+RSI vs BENCH | 0,000843 | 0,000546 | 0,00114 | 4,4e-38 | 0,000564 | 1,2e-13 | 2021:+3.56;2022:+18.76;2023:+10.07;2024:+1.36 |
| ETHUSDT | 5m | sign | 5 | BENCH+BB vs BENCH | 0,000496 | 0,000267 | 0,000725 | 5,2e-23 | 0,000319 | 3,21e-08 | 2021:+0.01;2022:+9.28;2023:+9.09;2024:+1.44 |
| ETHUSDT | 5m | sign | 5 | BENCH+ADX vs BENCH | 0,000451 | 0,000283 | 0,000619 | 4,78e-19 | 0,000176 | 6,08e-05 | 2021:-0.27;2022:+5.76;2023:+9.52;2024:+3.03 |
| ETHUSDT | 5m | sign | 5 | BENCH+ALL vs BENCH | 0,000797 | 0,000417 | 0,00118 | 1,91e-38 | 0,000331 | 1,05e-11 | 2021:+0.72;2022:+20.62;2023:+12.41;2024:-1.88 |
| ETHUSDT | 5m | sign | 10 | BENCH+EMA vs BENCH | 0,000314 | -3,21e-05 | 0,00066 | 2,86e-13 | 0,000718 | 5,29e-11 | 2021:-5.79;2022:+9.45;2023:+6.67;2024:+2.20 |
| ETHUSDT | 5m | sign | 10 | BENCH+RSI vs BENCH | 0,000625 | 0,000228 | 0,00102 | 7,08e-23 | 0,000552 | 8,58e-10 | 2021:-4.15;2022:+21.35;2023:+9.18;2024:-1.39 |
| ETHUSDT | 5m | sign | 10 | BENCH+BB vs BENCH | 0,000555 | 0,000186 | 0,000923 | 9,72e-19 | 0,000495 | 2,73e-08 | 2021:-5.85;2022:+17.53;2023:+10.74;2024:-0.26 |
| ETHUSDT | 5m | sign | 10 | BENCH+ADX vs BENCH | 0,000539 | 0,000248 | 0,00083 | 1,09e-13 | 0,000302 | 5,85e-05 | 2021:-2.51;2022:+8.55;2023:+12.83;2024:+2.67 |
| ETHUSDT | 5m | sign | 10 | BENCH+ALL vs BENCH | 0,000778 | 0,000234 | 0,00132 | 9,24e-27 | 0,000684 | 3,76e-11 | 2021:-9.65;2022:+29.68;2023:+17.12;2024:-6.06 |
| ETHUSDT | 5m | sign | 20 | BENCH+EMA vs BENCH | 0,000599 | 0,000198 | 0,001 | 2,23e-13 | 0,00108 | 1,05e-10 | 2021:-1.18;2022:+11.84;2023:+9.16;2024:+4.14 |
| ETHUSDT | 5m | sign | 20 | BENCH+RSI vs BENCH | 0,000501 | 3,76e-05 | 0,000964 | 1,06e-15 | 0,000607 | 1,07e-07 | 2021:+6.27;2022:+18.86;2023:+0.68;2024:-5.76 |
| ETHUSDT | 5m | sign | 20 | BENCH+MACD vs BENCH | 6,82e-05 | -0,0001 | 0,000236 | 7,48e-05 | 0,000172 | 0,000667 | 2021:-3.21;2022:+3.88;2023:-1.06;2024:+3.11 |
| ETHUSDT | 5m | sign | 20 | BENCH+BB vs BENCH | 0,000492 | 2,53e-05 | 0,000958 | 2,68e-14 | 0,000744 | 1,09e-08 | 2021:-0.63;2022:+18.86;2023:+3.57;2024:-2.13 |
| ETHUSDT | 5m | sign | 20 | BENCH+ADX vs BENCH | 0,000587 | 0,00026 | 0,000915 | 5,24e-10 | 0,000171 | 0,0077 | 2021:+1.53;2022:+4.80;2023:+13.36;2024:+3.80 |
| ETHUSDT | 5m | sign | 20 | BENCH+ALL vs BENCH | 0,000886 | 0,000178 | 0,00159 | 1,01e-19 | 0,00104 | 1,05e-09 | 2021:-0.78;2022:+30.64;2023:+12.78;2024:-7.21 |
| SOLUSDT | 5m | sign | 1 | BENCH+RSI vs BENCH | 2,02e-05 | -3,11e-05 | 7,15e-05 | 0,000455 | 5,23e-05 | 0,00122 | 2021:+0.74;2022:-0.19;2023:+1.42;2024:-1.15 |
| SOLUSDT | 5m | sign | 3 | BENCH+RSI vs BENCH | 1,26e-05 | -5,81e-05 | 8,34e-05 | 0,00564 | 0,000182 | 1,88e-06 | 2021:-0.62;2022:-1.28;2023:+2.72;2024:-0.31 |
| BTCUSDT | 15m | absret | 1 | BENCH+EMA vs BENCH | 0,00203 | 0,00154 | 0,00252 | 2,24e-69 | 0,000704 | 4,19e-16 | 2021:+36.38;2022:+9.24;2023:+9.13;2024:+31.05 |
| BTCUSDT | 15m | absret | 1 | BENCH+RSI vs BENCH | 0,00132 | 0,0009 | 0,00175 | 3,08e-54 | 0,000857 | 6,56e-21 | 2021:-1.77;2022:+10.04;2023:+17.69;2024:+25.45 |
| BTCUSDT | 15m | absret | 1 | BENCH+BB vs BENCH | 0,00433 | 0,00359 | 0,00507 | 2,09e-173 | 0,00261 | 2,32e-56 | 2021:+8.25;2022:+47.29;2023:+53.87;2024:+59.37 |
| BTCUSDT | 15m | absret | 1 | BENCH+ALL vs BENCH | 0,00523 | 0,00442 | 0,00604 | 1,21e-199 | 0,00286 | 1,69e-60 | 2021:+30.54;2022:+50.00;2023:+54.59;2024:+73.13 |
| BTCUSDT | 15m | absret | 3 | BENCH+EMA vs BENCH | 0,00076 | 0,00022 | 0,0013 | 1,41e-28 | 0,000239 | 6,39e-08 | 2021:+17.59;2022:-4.95;2023:+6.76;2024:+12.41 |
| BTCUSDT | 15m | absret | 3 | BENCH+RSI vs BENCH | 0,000542 | 0,00013 | 0,000955 | 2,9e-19 | 0,00058 | 1,43e-10 | 2021:-8.23;2022:+8.99;2023:+10.63;2024:+8.11 |
| BTCUSDT | 15m | absret | 3 | BENCH+BB vs BENCH | 0,00202 | 0,00144 | 0,00261 | 1,5e-60 | 0,000786 | 3,98e-17 | 2021:+4.80;2022:+25.83;2023:+25.43;2024:+22.49 |
| BTCUSDT | 15m | absret | 3 | BENCH+ALL vs BENCH | 0,00253 | 0,00176 | 0,0033 | 1,04e-75 | 0,00108 | 3,29e-23 | 2021:+19.96;2022:+20.07;2023:+29.50;2024:+30.48 |
| BTCUSDT | 15m | absret | 5 | BENCH+EMA vs BENCH | 0,000191 | -0,00041 | 0,000793 | 1,05e-14 | 0,00044 | 3,23e-07 | 2021:+3.87;2022:-2.62;2023:+0.19;2024:+7.09 |
| BTCUSDT | 15m | absret | 5 | BENCH+BB vs BENCH | 0,00142 | 0,000976 | 0,00186 | 6,74e-36 | 0,000812 | 6,24e-12 | 2021:+0.46;2022:+24.20;2023:+18.31;2024:+11.62 |
| BTCUSDT | 15m | absret | 5 | BENCH+ALL vs BENCH | 0,00168 | 0,000901 | 0,00246 | 8,32e-44 | 0,00139 | 2,35e-18 | 2021:+12.56;2022:+22.23;2023:+15.47;2024:+16.92 |
| BTCUSDT | 15m | absret | 10 | BENCH+EMA vs BENCH | 0,00016 | -0,000522 | 0,000842 | 1,75e-07 | 0,000333 | 0,000305 | 2021:-2.18;2022:-2.76;2023:+5.72;2024:+4.95 |
| BTCUSDT | 15m | absret | 10 | BENCH+BB vs BENCH | 0,00085 | 0,000486 | 0,00121 | 3,43e-20 | 0,000393 | 8,01e-06 | 2021:-3.88;2022:+15.18;2023:+16.28;2024:+3.80 |
| BTCUSDT | 15m | absret | 10 | BENCH+ALL vs BENCH | 0,00134 | 0,000301 | 0,00237 | 5,28e-25 | 0,000647 | 3,04e-09 | 2021:+9.39;2022:+14.72;2023:+24.52;2024:+1.60 |
| BTCUSDT | 15m | absret | 20 | BENCH+ALL vs BENCH | 0,00205 | 0,000596 | 0,0035 | 1,23e-18 | 0,00129 | 8,72e-08 | 2021:+35.56;2022:+7.09;2023:+33.84;2024:+2.63 |
| ETHUSDT | 15m | absret | 1 | BENCH+EMA vs BENCH | 0,00201 | 0,00148 | 0,00253 | 3,83e-73 | 0,00113 | 7,45e-23 | 2021:+46.16;2022:+5.96;2023:+8.14;2024:+27.14 |
| ETHUSDT | 15m | absret | 1 | BENCH+RSI vs BENCH | 0,000334 | -0,000197 | 0,000866 | 1,67e-37 | 0,000577 | 7,44e-18 | 2021:-0.91;2022:-0.59;2023:+4.00;2024:+10.99 |
| ETHUSDT | 15m | absret | 1 | BENCH+BB vs BENCH | 0,00193 | 0,00119 | 0,00267 | 4,69e-108 | 0,00163 | 3,64e-40 | 2021:+4.44;2022:+18.58;2023:+25.96;2024:+25.02 |
| ETHUSDT | 15m | absret | 1 | BENCH+ALL vs BENCH | 0,0029 | 0,00207 | 0,00373 | 2,1e-139 | 0,00236 | 1,12e-51 | 2021:+37.53;2022:+10.93;2023:+27.63;2024:+41.99 |
| ETHUSDT | 15m | absret | 3 | BENCH+EMA vs BENCH | 0,000448 | -0,000159 | 0,00105 | 1,97e-28 | 0,000579 | 5,38e-12 | 2021:+33.01;2022:-15.69;2023:-6.29;2024:+12.96 |
| ETHUSDT | 15m | absret | 3 | BENCH+BB vs BENCH | 0,000697 | 0,000167 | 0,00123 | 2,78e-31 | 0,00181 | 3,78e-26 | 2021:-6.21;2022:+10.42;2023:+7.43;2024:+15.84 |
| ETHUSDT | 15m | absret | 3 | BENCH+ALL vs BENCH | 0,00133 | 0,000566 | 0,0021 | 7,25e-57 | 0,00198 | 1,78e-29 | 2021:+23.75;2022:-8.67;2023:+12.12;2024:+27.97 |
| ETHUSDT | 15m | absret | 5 | BENCH+EMA vs BENCH | 1,1e-05 | -0,000597 | 0,000619 | 6,97e-14 | 0,000522 | 3,34e-08 | 2021:+8.25;2022:-10.31;2023:-8.48;2024:+15.52 |
| ETHUSDT | 15m | absret | 5 | BENCH+BB vs BENCH | 0,000527 | 8,68e-05 | 0,000967 | 7,7e-18 | 0,00112 | 4,65e-14 | 2021:+0.63;2022:+14.11;2023:+4.49;2024:+1.49 |
| ETHUSDT | 15m | absret | 5 | BENCH+ALL vs BENCH | 0,000999 | 0,000262 | 0,00174 | 1,3e-33 | 0,00154 | 3,48e-18 | 2021:+15.80;2022:-3.01;2023:+6.78;2024:+22.79 |
| ETHUSDT | 15m | absret | 10 | BENCH+BB vs BENCH | 0,000267 | -3,91e-06 | 0,000538 | 2,07e-08 | 0,000591 | 4,11e-08 | 2021:-2.11;2022:+6.15;2023:+4.14;2024:+1.71 |
| ETHUSDT | 15m | absret | 10 | BENCH+ALL vs BENCH | 0,000588 | -0,000367 | 0,00154 | 4,29e-18 | 0,00099 | 4,73e-09 | 2021:-6.06;2022:-21.74;2023:+17.84;2024:+30.29 |
| ETHUSDT | 15m | absret | 20 | BENCH+BB vs BENCH | 0,000181 | -0,000112 | 0,000473 | 0,000201 | 0,000364 | 0,00248 | 2021:+5.34;2022:+6.00;2023:-0.11;2024:-3.49 |
| ETHUSDT | 15m | absret | 20 | BENCH+ALL vs BENCH | 0,00196 | 0,000548 | 0,00338 | 3,59e-18 | 0,00256 | 3,14e-09 | 2021:+19.40;2022:-18.73;2023:+41.61;2024:+29.08 |
| SOLUSDT | 15m | absret | 1 | BENCH+EMA vs BENCH | 0,000912 | 0,000642 | 0,00118 | 1,42e-39 | 0,00146 | 9,79e-26 | 2021:+40.01;2022:+3.77;2023:+0.25;2024:+42.34 |
| SOLUSDT | 15m | absret | 1 | BENCH+RSI vs BENCH | 0,000649 | 0,000411 | 0,000886 | 1,65e-30 | 0,000506 | 5,66e-12 | 2021:+2.14;2022:+8.13;2023:+6.79;2024:+3.57 |
| SOLUSDT | 15m | absret | 1 | BENCH+BB vs BENCH | 0,00127 | 0,000976 | 0,00157 | 1,08e-51 | 0,0012 | 5,65e-22 | 2021:+4.27;2022:+13.46;2023:+14.02;2024:+10.65 |
| SOLUSDT | 15m | absret | 1 | BENCH+ALL vs BENCH | 0,00148 | 0,00109 | 0,00187 | 3,09e-64 | 0,00108 | 4,24e-25 | 2021:+15.24;2022:+10.30;2023:+11.52;2024:+42.14 |
| SOLUSDT | 15m | absret | 3 | BENCH+EMA vs BENCH | 0,000293 | -1,66e-05 | 0,000603 | 1,94e-18 | 0,000475 | 1,07e-08 | 2021:+15.45;2022:-2.62;2023:+1.12;2024:+12.98 |
| SOLUSDT | 15m | absret | 3 | BENCH+BB vs BENCH | 0,000378 | 0,000112 | 0,000643 | 1,67e-16 | 0,000431 | 2,79e-08 | 2021:-12.13;2022:+5.67;2023:+7.25;2024:-1.44 |
| SOLUSDT | 15m | absret | 3 | BENCH+ALL vs BENCH | 0,000193 | -0,000203 | 0,000589 | 3,31e-23 | 0,000724 | 3,1e-13 | 2021:-11.12;2022:-2.88;2023:+5.93;2024:+7.98 |
| SOLUSDT | 15m | absret | 5 | BENCH+EMA vs BENCH | 0,000173 | -0,000192 | 0,000538 | 3,46e-12 | 0,000449 | 7,16e-07 | 2021:+2.44;2022:+2.38;2023:-0.39;2024:+7.11 |
| SOLUSDT | 15m | absret | 5 | BENCH+RSI vs BENCH | 0,000324 | 3,35e-05 | 0,000614 | 6,76e-13 | 5,91e-05 | 0,00123 | 2021:+9.27;2022:+5.97;2023:+4.26;2024:-11.96 |
| SOLUSDT | 15m | absret | 5 | BENCH+BB vs BENCH | 0,000364 | 0,000105 | 0,000624 | 8,73e-13 | 8,78e-05 | 0,000416 | 2021:+9.51;2022:+3.17;2023:+6.37;2024:-9.80 |
| SOLUSDT | 15m | absret | 5 | BENCH+ALL vs BENCH | 3,84e-05 | -0,000437 | 0,000514 | 1,47e-17 | 0,000745 | 3,92e-12 | 2021:-17.62;2022:-1.32;2023:+6.05;2024:-0.44 |
| SOLUSDT | 15m | absret | 10 | BENCH+ADX vs BENCH | 4,15e-05 | -0,000181 | 0,000265 | 0,0157 | 0,000321 | 0,00221 | 2021:+2.76;2022:-6.30;2023:+2.43;2024:+5.88 |
| SOLUSDT | 15m | absret | 20 | BENCH+ADX vs BENCH | 9,76e-05 | -0,000301 | 0,000497 | 0,00567 | 0,000927 | 0,000186 | 2021:+5.44;2022:-3.47;2023:+0.73;2024:+6.17 |
| BTCUSDT | 15m | rv | 1 | BENCH+EMA vs BENCH | 0,00186 | 0,00137 | 0,00235 | 2,4e-64 | 0,000512 | 2,22e-13 | 2021:+33.94;2022:+8.60;2023:+7.45;2024:+28.93 |
| BTCUSDT | 15m | rv | 1 | BENCH+RSI vs BENCH | 0,00125 | 0,000826 | 0,00168 | 2e-53 | 0,000778 | 6,77e-21 | 2021:-3.39;2022:+9.76;2023:+16.95;2024:+24.11 |
| BTCUSDT | 15m | rv | 1 | BENCH+BB vs BENCH | 0,00416 | 0,00341 | 0,0049 | 8,33e-171 | 0,0024 | 1,51e-54 | 2021:+6.62;2022:+45.68;2023:+51.46;2024:+56.59 |
| BTCUSDT | 15m | rv | 1 | BENCH+ALL vs BENCH | 0,00493 | 0,00411 | 0,00574 | 7,09e-192 | 0,00254 | 1,27e-56 | 2021:+26.65;2022:+47.99;2023:+50.81;2024:+69.19 |
| BTCUSDT | 15m | rv | 3 | BENCH+EMA vs BENCH | 0,00338 | 0,0026 | 0,00417 | 1,33e-84 | 0,000871 | 6,49e-19 | 2021:+81.19;2022:+9.45;2023:+13.69;2024:+55.21 |
| BTCUSDT | 15m | rv | 3 | BENCH+RSI vs BENCH | 0,00169 | 0,00112 | 0,00227 | 1,51e-52 | 0,000824 | 5,72e-18 | 2021:+7.24;2022:+4.65;2023:+19.17;2024:+39.12 |
| BTCUSDT | 15m | rv | 3 | BENCH+BB vs BENCH | 0,00502 | 0,00417 | 0,00587 | 3,43e-158 | 0,00331 | 9,76e-57 | 2021:+13.66;2022:+46.78;2023:+55.98;2024:+82.25 |
| BTCUSDT | 15m | rv | 3 | BENCH+ALL vs BENCH | 0,00712 | 0,00603 | 0,00821 | 2,47e-201 | 0,0035 | 3,26e-61 | 2021:+68.07;2022:+56.44;2023:+64.52;2024:+107.10 |
| BTCUSDT | 15m | rv | 5 | BENCH+EMA vs BENCH | 0,00296 | 0,00206 | 0,00387 | 8,9e-67 | 0,00077 | 1,57e-15 | 2021:+78.52;2022:+6.42;2023:+11.86;2024:+48.31 |
| BTCUSDT | 15m | rv | 5 | BENCH+RSI vs BENCH | 0,00115 | 0,000588 | 0,00171 | 3,42e-32 | 0,000533 | 1,34e-11 | 2021:+4.91;2022:+3.58;2023:+12.85;2024:+26.11 |
| BTCUSDT | 15m | rv | 5 | BENCH+BB vs BENCH | 0,0041 | 0,00329 | 0,00491 | 9,4e-109 | 0,00241 | 7,23e-37 | 2021:+15.98;2022:+44.68;2023:+43.19;2024:+57.47 |
| BTCUSDT | 15m | rv | 5 | BENCH+ALL vs BENCH | 0,00627 | 0,00509 | 0,00744 | 8,26e-148 | 0,00263 | 2,63e-42 | 2021:+71.93;2022:+55.95;2023:+55.50;2024:+77.42 |
| BTCUSDT | 15m | rv | 10 | BENCH+EMA vs BENCH | 0,0023 | 0,00117 | 0,00344 | 1,96e-41 | 0,000672 | 7,87e-11 | 2021:+68.94;2022:-5.59;2023:+12.25;2024:+41.14 |
| BTCUSDT | 15m | rv | 10 | BENCH+RSI vs BENCH | 0,000616 | 0,000154 | 0,00108 | 7,99e-14 | 0,000298 | 1,98e-05 | 2021:+5.95;2022:+2.94;2023:+4.26;2024:+15.20 |
| BTCUSDT | 15m | rv | 10 | BENCH+BB vs BENCH | 0,003 | 0,00229 | 0,00372 | 3,95e-57 | 0,00125 | 2,15e-15 | 2021:+23.71;2022:+36.21;2023:+27.38;2024:+34.17 |
| BTCUSDT | 15m | rv | 10 | BENCH+ALL vs BENCH | 0,00494 | 0,0036 | 0,00629 | 2,92e-84 | 0,0014 | 1,54e-21 | 2021:+70.02;2022:+37.00;2023:+47.67;2024:+49.91 |
| BTCUSDT | 15m | rv | 20 | BENCH+EMA vs BENCH | 0,00131 | -4,71e-05 | 0,00266 | 9,47e-20 | 0,000749 | 7,89e-07 | 2021:+57.23;2022:-24.54;2023:+10.39;2024:+28.26 |
| BTCUSDT | 15m | rv | 20 | BENCH+BB vs BENCH | 0,00201 | 0,00142 | 0,0026 | 7,52e-28 | 0,000702 | 3,05e-06 | 2021:+18.62;2022:+22.93;2023:+14.20;2024:+32.15 |
| BTCUSDT | 15m | rv | 20 | BENCH+ALL vs BENCH | 0,00307 | 0,00151 | 0,00463 | 1,91e-38 | 0,000554 | 7,46e-10 | 2021:+55.79;2022:-0.27;2023:+36.44;2024:+34.81 |
| ETHUSDT | 15m | rv | 1 | BENCH+EMA vs BENCH | 0,00187 | 0,00135 | 0,00239 | 1,89e-71 | 0,000875 | 1,77e-20 | 2021:+40.16;2022:+2.81;2023:+12.72;2024:+24.74 |
| ETHUSDT | 15m | rv | 1 | BENCH+RSI vs BENCH | 0,000224 | -0,0003 | 0,000749 | 2,22e-34 | 0,000582 | 1,98e-18 | 2021:-3.99;2022:-0.84;2023:+4.12;2024:+8.85 |
| ETHUSDT | 15m | rv | 1 | BENCH+BB vs BENCH | 0,00156 | 0,000796 | 0,00233 | 3,21e-105 | 0,000978 | 7,1e-34 | 2021:+3.61;2022:+10.99;2023:+23.92;2024:+18.90 |
| ETHUSDT | 15m | rv | 1 | BENCH+ALL vs BENCH | 0,00224 | 0,00139 | 0,0031 | 8,77e-131 | 0,00127 | 2,21e-41 | 2021:+38.31;2022:-7.06;2023:+25.63;2024:+33.71 |
| ETHUSDT | 15m | rv | 3 | BENCH+EMA vs BENCH | 0,00282 | 0,00202 | 0,00362 | 1,59e-75 | 0,00167 | 5,31e-24 | 2021:+106.99;2022:+6.85;2023:-6.15;2024:+50.05 |
| ETHUSDT | 15m | rv | 3 | BENCH+BB vs BENCH | 0,00171 | 0,000966 | 0,00246 | 4,06e-81 | 0,00365 | 2,22e-52 | 2021:+4.94;2022:+17.11;2023:+18.33;2024:+26.49 |
| ETHUSDT | 15m | rv | 3 | BENCH+ALL vs BENCH | 0,00428 | 0,00328 | 0,00528 | 2,54e-139 | 0,00509 | 1,43e-63 | 2021:+84.77;2022:+17.76;2023:+22.61;2024:+74.03 |
| ETHUSDT | 15m | rv | 5 | BENCH+EMA vs BENCH | 0,0023 | 0,00137 | 0,00323 | 8,9e-58 | 0,00164 | 2,77e-20 | 2021:+108.79;2022:-2.22;2023:-10.70;2024:+52.16 |
| ETHUSDT | 15m | rv | 5 | BENCH+BB vs BENCH | 0,000934 | 0,00024 | 0,00163 | 8,64e-46 | 0,00276 | 2,42e-33 | 2021:+8.01;2022:+13.81;2023:+8.17;2024:+8.50 |
| ETHUSDT | 15m | rv | 5 | BENCH+ALL vs BENCH | 0,00362 | 0,00253 | 0,00471 | 6,21e-100 | 0,00447 | 4,11e-46 | 2021:+91.21;2022:+8.17;2023:+15.62;2024:+65.67 |
| ETHUSDT | 15m | rv | 10 | BENCH+EMA vs BENCH | 0,00105 | -0,00011 | 0,00222 | 1,48e-30 | 0,0021 | 2,95e-15 | 2021:+98.00;2022:-17.16;2023:-19.35;2024:+42.53 |
| ETHUSDT | 15m | rv | 10 | BENCH+BB vs BENCH | 0,000491 | -0,000109 | 0,00109 | 1,52e-18 | 0,0016 | 3,43e-14 | 2021:+16.07;2022:+16.43;2023:-0.05;2024:-4.88 |
| ETHUSDT | 15m | rv | 10 | BENCH+ALL vs BENCH | 0,00242 | 0,00116 | 0,00369 | 1,43e-52 | 0,00401 | 1,37e-26 | 2021:+85.78;2022:-3.97;2023:+5.02;2024:+51.48 |
| ETHUSDT | 15m | rv | 20 | BENCH+EMA vs BENCH | 0,000306 | -0,00109 | 0,0017 | 1,21e-17 | 0,00233 | 6,33e-10 | 2021:+86.71;2022:-36.43;2023:-15.71;2024:+27.63 |
| ETHUSDT | 15m | rv | 20 | BENCH+BB vs BENCH | 0,000291 | -0,000177 | 0,000759 | 5,95e-08 | 0,000933 | 6,81e-06 | 2021:+13.53;2022:+15.04;2023:-2.73;2024:-3.89 |
| ETHUSDT | 15m | rv | 20 | BENCH+ALL vs BENCH | 0,00162 | 0,000177 | 0,00306 | 1,32e-30 | 0,00346 | 3,79e-14 | 2021:+75.39;2022:-28.35;2023:+6.95;2024:+40.39 |
| SOLUSDT | 15m | rv | 1 | BENCH+EMA vs BENCH | 0,000448 | 0,000236 | 0,00066 | 3,92e-19 | 0,00109 | 1,98e-18 | 2021:+28.59;2022:+1.42;2023:-1.91;2024:+39.35 |
| SOLUSDT | 15m | rv | 1 | BENCH+RSI vs BENCH | 0,000332 | 0,000164 | 0,0005 | 2,12e-17 | 0,000453 | 1,54e-09 | 2021:-2.21;2022:+4.97;2023:+4.06;2024:-3.81 |
| SOLUSDT | 15m | rv | 1 | BENCH+BB vs BENCH | 0,000804 | 0,000575 | 0,00103 | 8,55e-35 | 0,000907 | 3,36e-16 | 2021:-3.32;2022:+8.71;2023:+9.74;2024:+1.76 |
| SOLUSDT | 15m | rv | 3 | BENCH+EMA vs BENCH | 0,00492 | 0,00408 | 0,00577 | 4,91e-118 | 0,000825 | 3,4e-19 | 2021:+92.92;2022:+34.82;2023:+33.63;2024:+68.74 |
| SOLUSDT | 15m | rv | 3 | BENCH+BB vs BENCH | 0,00284 | 0,00225 | 0,00343 | 1,09e-94 | 0,0014 | 2,15e-30 | 2021:+18.57;2022:+20.65;2023:+35.83;2024:+34.71 |
| SOLUSDT | 15m | rv | 3 | BENCH+ALL vs BENCH | 0,00528 | 0,00431 | 0,00625 | 8,86e-148 | 0,00241 | 1,06e-43 | 2021:+62.25;2022:+31.98;2023:+50.04;2024:+87.34 |
| SOLUSDT | 15m | rv | 5 | BENCH+EMA vs BENCH | 0,00547 | 0,00439 | 0,00656 | 7,46e-101 | 0,000221 | 6,93e-13 | 2021:+85.03;2022:+43.30;2023:+43.29;2024:+63.02 |
| SOLUSDT | 15m | rv | 5 | BENCH+BB vs BENCH | 0,00262 | 0,00192 | 0,00331 | 9,9e-70 | 0,000717 | 2,66e-17 | 2021:+10.95;2022:+21.34;2023:+41.47;2024:+22.51 |
| SOLUSDT | 15m | rv | 5 | BENCH+ALL vs BENCH | 0,00554 | 0,0043 | 0,00677 | 3,46e-118 | 0,00143 | 2,18e-28 | 2021:+51.47;2022:+36.54;2023:+62.00;2024:+76.91 |
| SOLUSDT | 15m | rv | 10 | BENCH+ALL vs BENCH | 0,00346 | 0,00199 | 0,00493 | 1,7e-66 | 0,000109 | 4,04e-12 | 2021:-3.37;2022:+26.65;2023:+48.28;2024:+57.00 |
| BTCUSDT | 15m | sign | 1 | BENCH+RSI vs BENCH | 0,002 | 0,0016 | 0,0024 | 1,52e-64 | 0,000278 | 3,9e-10 | 2021:+6.51;2022:+26.12;2023:+31.27;2024:+16.06 |
| BTCUSDT | 15m | sign | 1 | BENCH+MACD vs BENCH | 4,68e-05 | -0,000119 | 0,000213 | 0,00042 | 3,59e-05 | 0,0355 | 2021:+2.26;2022:-0.46;2023:-2.57;2024:+2.63 |
| BTCUSDT | 15m | sign | 1 | BENCH+BB vs BENCH | 0,00157 | 0,0012 | 0,00194 | 4,12e-50 | 0,000281 | 1,71e-08 | 2021:+9.99;2022:+24.67;2023:+20.27;2024:+8.03 |
| BTCUSDT | 15m | sign | 3 | BENCH+RSI vs BENCH | 0,00225 | 0,00157 | 0,00293 | 8,84e-45 | 6,1e-05 | 1,4e-07 | 2021:+3.53;2022:+32.43;2023:+47.29;2024:+6.82 |
| BTCUSDT | 15m | sign | 3 | BENCH+BB vs BENCH | 0,00158 | 0,000923 | 0,00224 | 3,36e-32 | 5,02e-05 | 5,96e-06 | 2021:+9.52;2022:+34.83;2023:+18.04;2024:+0.82 |
| BTCUSDT | 15m | sign | 10 | BENCH+EMA vs BENCH | 0,00134 | 0,000491 | 0,00218 | 2,13e-14 | 5,52e-06 | 0,00229 | 2021:-13.53;2022:+26.21;2023:+33.17;2024:+7.55 |
| BTCUSDT | 15m | sign | 10 | BENCH+MACD vs BENCH | 0,000201 | -0,000105 | 0,000507 | 0,000965 | 0,00047 | 0,000659 | 2021:+4.45;2022:+0.80;2023:+0.83;2024:+1.97 |
| BTCUSDT | 15m | sign | 20 | BENCH+EMA vs BENCH | 0,00168 | 0,000729 | 0,00264 | 2,04e-12 | 0,00022 | 0,00612 | 2021:-7.12;2022:+19.45;2023:+43.04;2024:+11.99 |
| BTCUSDT | 15m | sign | 20 | BENCH+MACD vs BENCH | 0,000251 | -7,94e-05 | 0,000582 | 0,000571 | 0,000215 | 0,0242 | 2021:-5.33;2022:+2.85;2023:+10.65;2024:+1.89 |
| ETHUSDT | 15m | sign | 1 | BENCH+EMA vs BENCH | 0,000387 | 0,000105 | 0,000669 | 1,4e-14 | 0,000225 | 1,63e-05 | 2021:+0.70;2022:+13.49;2023:+1.54;2024:-0.24 |
| ETHUSDT | 15m | sign | 1 | BENCH+RSI vs BENCH | 0,00118 | 0,00087 | 0,00148 | 8,65e-39 | 0,00101 | 2,53e-16 | 2021:+4.84;2022:+14.91;2023:+20.58;2024:+6.76 |
| ETHUSDT | 15m | sign | 1 | BENCH+MACD vs BENCH | 2,67e-05 | -9,36e-05 | 0,000147 | 0,00886 | 0,000174 | 0,000583 | 2021:-1.13;2022:+1.06;2023:-0.22;2024:+1.35 |
| ETHUSDT | 15m | sign | 1 | BENCH+BB vs BENCH | 0,000972 | 0,0007 | 0,00124 | 2,18e-32 | 0,000849 | 7,42e-14 | 2021:+3.23;2022:+15.81;2023:+12.90;2024:+6.91 |
| ETHUSDT | 15m | sign | 1 | BENCH+ALL vs BENCH | 0,00164 | 0,00115 | 0,00213 | 1,51e-53 | 0,000966 | 2,43e-18 | 2021:+9.34;2022:+30.03;2023:+18.39;2024:+7.89 |
| ETHUSDT | 15m | sign | 3 | BENCH+EMA vs BENCH | 0,00031 | -0,000121 | 0,000741 | 1,15e-09 | 0,000288 | 0,000182 | 2021:+1.00;2022:+13.78;2023:-0.72;2024:-1.65 |
| ETHUSDT | 15m | sign | 3 | BENCH+RSI vs BENCH | 0,00126 | 0,00075 | 0,00178 | 3,9e-26 | 0,00067 | 2,49e-08 | 2021:+5.18;2022:+19.31;2023:+24.75;2024:+1.36 |
| ETHUSDT | 15m | sign | 3 | BENCH+BB vs BENCH | 0,0011 | 0,000674 | 0,00153 | 1,31e-22 | 0,000818 | 1,07e-08 | 2021:+4.31;2022:+21.86;2023:+15.78;2024:+2.20 |
| ETHUSDT | 15m | sign | 3 | BENCH+ADX vs BENCH | 0,000307 | 0,000108 | 0,000506 | 4,48e-07 | 0,000177 | 0,00822 | 2021:+1.05;2022:+0.95;2023:+7.02;2024:+3.24 |
| ETHUSDT | 15m | sign | 3 | BENCH+ALL vs BENCH | 0,00135 | 0,000672 | 0,00203 | 8,05e-31 | 0,000945 | 9,81e-12 | 2021:-0.98;2022:+29.89;2023:+19.92;2024:+5.14 |
| ETHUSDT | 15m | sign | 5 | BENCH+EMA vs BENCH | 5,96e-05 | -0,000449 | 0,000569 | 1,38e-05 | 0,00053 | 7,21e-05 | 2021:-2.63;2022:+13.25;2023:-7.22;2024:-1.02 |
| ETHUSDT | 15m | sign | 5 | BENCH+RSI vs BENCH | 0,00132 | 0,000695 | 0,00194 | 4,75e-21 | 0,000673 | 1,01e-06 | 2021:+4.33;2022:+17.39;2023:+22.96;2024:+7.93 |
| ETHUSDT | 15m | sign | 5 | BENCH+BB vs BENCH | 0,0012 | 0,000634 | 0,00177 | 1,22e-18 | 0,00107 | 2,65e-08 | 2021:+7.21;2022:+22.91;2023:+9.82;2024:+8.19 |
| ETHUSDT | 15m | sign | 5 | BENCH+ADX vs BENCH | 0,00071 | 0,0004 | 0,00102 | 1,25e-11 | 0,000168 | 0,0117 | 2021:+4.37;2022:+1.99;2023:+14.62;2024:+7.41 |
| ETHUSDT | 15m | sign | 5 | BENCH+ALL vs BENCH | 0,00121 | 0,000396 | 0,00202 | 1,34e-22 | 0,000761 | 2,96e-08 | 2021:+1.50;2022:+25.72;2023:+14.09;2024:+6.98 |
| ETHUSDT | 15m | sign | 10 | BENCH+EMA vs BENCH | 0,000441 | -0,000281 | 0,00116 | 1,27e-06 | 0,000766 | 0,000143 | 2021:+14.09;2022:+13.97;2023:-0.70;2024:-9.66 |
| ETHUSDT | 15m | sign | 10 | BENCH+BB vs BENCH | 0,00119 | 0,000491 | 0,00189 | 1,46e-12 | 0,000886 | 3,57e-05 | 2021:+11.50;2022:+22.17;2023:+10.04;2024:+3.99 |
| ETHUSDT | 15m | sign | 10 | BENCH+ALL vs BENCH | 0,000752 | -0,000326 | 0,00183 | 7,22e-12 | 0,000568 | 6,94e-05 | 2021:+6.83;2022:+14.06;2023:+18.21;2024:-8.98 |
| ETHUSDT | 15m | sign | 20 | BENCH+EMA vs BENCH | 0,000795 | 1,41e-05 | 0,00158 | 1,17e-06 | 0,000978 | 0,000559 | 2021:+18.04;2022:+1.49;2023:+13.04;2024:-0.72 |
| ETHUSDT | 15m | sign | 20 | BENCH+BB vs BENCH | 0,00138 | 0,000606 | 0,00216 | 3,94e-11 | 0,000406 | 0,00458 | 2021:+17.40;2022:+16.21;2023:+15.82;2024:+5.98 |
| ETHUSDT | 15m | sign | 20 | BENCH+ALL vs BENCH | 0,00103 | -0,000228 | 0,0023 | 2,6e-09 | 0,000186 | 0,0034 | 2021:+7.35;2022:-1.79;2023:+31.39;2024:+4.41 |
| SOLUSDT | 15m | sign | 1 | BENCH+EMA vs BENCH | 5,57e-05 | -0,000203 | 0,000314 | 5,06e-07 | 5,67e-05 | 0,00482 | 2021:+2.14;2022:-4.40;2023:+2.39;2024:+2.10 |
| SOLUSDT | 15m | sign | 1 | BENCH+RSI vs BENCH | 0,000225 | 5,48e-05 | 0,000395 | 2,12e-08 | 0,00054 | 1,64e-09 | 2021:+0.82;2022:+2.38;2023:+6.52;2024:-0.70 |
| SOLUSDT | 15m | sign | 3 | BENCH+RSI vs BENCH | 7,58e-05 | -6,16e-05 | 0,000213 | 0,00805 | 0,000387 | 6,32e-05 | 2021:-0.85;2022:-1.12;2023:+4.84;2024:+0.16 |
| BTCUSDT | 1h | absret | 1 | BENCH+BB vs BENCH | 0,000164 | -0,000879 | 0,00121 | 9,74e-09 | 0,00199 | 3,74e-10 | 2021:-16.64;2022:-23.00;2023:+25.83;2024:+14.45 |
| BTCUSDT | 1h | absret | 3 | BENCH+BB vs BENCH | 0,000305 | -0,00036 | 0,00097 | 0,000395 | 0,000373 | 0,00825 | 2021:-6.85;2022:-10.21;2023:+16.09;2024:+11.24 |
| ETHUSDT | 1h | absret | 1 | BENCH+EMA vs BENCH | 0,00162 | 0,000607 | 0,00263 | 1,84e-17 | 0,0008 | 3,29e-05 | 2021:+37.96;2022:-18.27;2023:+11.79;2024:+37.23 |
| ETHUSDT | 1h | absret | 1 | BENCH+ALL vs BENCH | 0,00121 | -0,000325 | 0,00274 | 2,99e-23 | 0,00208 | 7,77e-11 | 2021:+16.95;2022:-25.33;2023:+8.78;2024:+51.36 |
| SOLUSDT | 1h | absret | 1 | BENCH+EMA vs BENCH | 0,000563 | -0,000183 | 0,00131 | 5,95e-11 | 0,00149 | 1,91e-07 | 2021:+3.09;2022:+11.35;2023:-1.59;2024:+21.68 |
| SOLUSDT | 1h | absret | 1 | BENCH+RSI vs BENCH | 0,000242 | -0,000422 | 0,000906 | 7,9e-05 | 0,000341 | 0,00641 | 2021:+15.08;2022:-2.23;2023:+2.37;2024:+2.29 |
| SOLUSDT | 1h | absret | 3 | BENCH+EMA vs BENCH | 7,88e-05 | -0,000861 | 0,00102 | 1,28e-05 | 0,000955 | 7,69e-05 | 2021:+34.38;2022:-20.86;2023:+0.96;2024:+12.72 |
| SOLUSDT | 1h | absret | 10 | BENCH+EMA vs BENCH | 5,21e-05 | -0,00102 | 0,00112 | 0,0201 | 0,000498 | 0,0335 | 2021:-5.50;2022:+6.41;2023:-12.36;2024:+20.00 |
| BTCUSDT | 1h | rv | 1 | BENCH+BB vs BENCH | 0,000134 | -0,000892 | 0,00116 | 3e-08 | 0,00194 | 7,29e-10 | 2021:-14.22;2022:-23.73;2023:+24.64;2024:+13.21 |
| BTCUSDT | 1h | rv | 5 | BENCH+MACD vs BENCH | 0,000272 | -0,000191 | 0,000736 | 0,0149 | 0,000806 | 0,00162 | 2021:+8.53;2022:-1.35;2023:+2.17;2024:+3.51 |
| BTCUSDT | 1h | rv | 10 | BENCH+MACD vs BENCH | 0,000276 | -0,000469 | 0,00102 | 0,0143 | 0,000669 | 0,0135 | 2021:+17.27;2022:+1.90;2023:+3.46;2024:-11.24 |
| BTCUSDT | 1h | rv | 20 | BENCH+MACD vs BENCH | 0,000242 | -0,000218 | 0,000702 | 0,0128 | 0,000646 | 0,0094 | 2021:+8.90;2022:+0.57;2023:+1.13;2024:+2.22 |
| BTCUSDT | 1h | rv | 20 | BENCH+BB vs BENCH | 0,00125 | -0,00275 | 0,00525 | 1,37e-06 | 0,00297 | 0,000428 | 2021:+93.30;2022:-89.26;2023:+39.65;2024:+9.40 |
| BTCUSDT | 1h | rv | 20 | BENCH+ALL vs BENCH | 0,00104 | -0,00474 | 0,00683 | 2,5e-11 | 0,00405 | 1,02e-06 | 2021:-37.53;2022:-22.52;2023:+32.02;2024:+46.19 |
| ETHUSDT | 1h | rv | 1 | BENCH+EMA vs BENCH | 0,0015 | 0,000504 | 0,00249 | 4,88e-17 | 0,000689 | 0,000107 | 2021:+38.33;2022:-19.83;2023:+12.08;2024:+33.72 |
| ETHUSDT | 1h | rv | 1 | BENCH+ALL vs BENCH | 0,0008 | -0,000715 | 0,00232 | 2,97e-22 | 0,00204 | 1,83e-10 | 2021:+8.50;2022:-33.50;2023:+10.91;2024:+46.96 |
| ETHUSDT | 1h | rv | 3 | BENCH+EMA vs BENCH | 0,00166 | -1,3e-05 | 0,00334 | 8,57e-16 | 0,00458 | 2,47e-12 | 2021:+72.34;2022:-39.69;2023:+4.78;2024:+52.36 |
| ETHUSDT | 1h | rv | 5 | BENCH+EMA vs BENCH | 0,0011 | -0,000969 | 0,00317 | 2,87e-12 | 0,00517 | 2,58e-10 | 2021:+76.38;2022:-40.11;2023:-2.16;2024:+42.00 |
| ETHUSDT | 1h | rv | 5 | BENCH+MACD vs BENCH | 6,21e-05 | -0,000615 | 0,00074 | 0,0214 | 0,000668 | 0,0147 | 2021:+15.34;2022:-8.74;2023:+0.62;2024:-2.46 |
| ETHUSDT | 1h | rv | 10 | BENCH+EMA vs BENCH | 0,000314 | -0,00257 | 0,0032 | 6,47e-10 | 0,00281 | 2,75e-05 | 2021:+76.78;2022:-44.91;2023:-5.71;2024:+17.47 |
| ETHUSDT | 1h | rv | 20 | BENCH+EMA vs BENCH | 0,000422 | -0,00362 | 0,00446 | 2,57e-09 | 0,0038 | 2,78e-05 | 2021:+85.57;2022:-28.21;2023:-17.70;2024:+35.04 |
| ETHUSDT | 1h | rv | 20 | BENCH+MACD vs BENCH | 0,000295 | -0,000396 | 0,000987 | 0,000556 | 0,000813 | 0,00704 | 2021:+7.84;2022:+9.70;2023:+0.09;2024:-0.65 |
| SOLUSDT | 1h | rv | 1 | BENCH+EMA vs BENCH | 5,22e-05 | -0,000494 | 0,000598 | 9,39e-06 | 0,000902 | 7,82e-05 | 2021:-11.94;2022:+5.58;2023:-3.76;2024:+18.26 |
| SOLUSDT | 1h | rv | 3 | BENCH+EMA vs BENCH | 0,00374 | 0,00202 | 0,00547 | 1,34e-23 | 0,00364 | 1,77e-12 | 2021:+43.41;2022:+31.84;2023:+25.77;2024:+60.05 |
| SOLUSDT | 1h | rv | 5 | BENCH+EMA vs BENCH | 0,00352 | 0,00152 | 0,00552 | 8,43e-18 | 0,00401 | 6,38e-11 | 2021:+50.37;2022:+24.71;2023:+23.36;2024:+56.94 |
| SOLUSDT | 1h | rv | 10 | BENCH+EMA vs BENCH | 0,00243 | 0,000114 | 0,00475 | 1,15e-09 | 0,00359 | 3,44e-07 | 2021:+47.19;2022:+8.63;2023:+9.57;2024:+55.96 |
| SOLUSDT | 1h | rv | 20 | BENCH+EMA vs BENCH | 0,00404 | 0,00101 | 0,00707 | 3,74e-09 | 0,00444 | 6,3e-07 | 2021:+53.43;2022:+18.09;2023:+18.51;2024:+106.44 |
| SOLUSDT | 1h | rv | 20 | BENCH+MACD vs BENCH | 0,000641 | 5,98e-05 | 0,00122 | 0,000687 | 0,00104 | 0,00229 | 2021:+0.22;2022:+4.12;2023:+4.21;2024:+19.58 |
| ETHUSDT | 1h | sign | 1 | BENCH+BB vs BENCH | 0,000303 | -0,000288 | 0,000895 | 0,000226 | 0,000323 | 0,0116 | 2021:-10.38;2022:+9.14;2023:+4.72;2024:+8.61 |
| ETHUSDT | 1h | sign | 3 | BENCH+BB vs BENCH | 0,000516 | -0,000454 | 0,00149 | 3,1e-05 | 0,00093 | 0,00126 | 2021:-8.13;2022:+16.33;2023:+5.67;2024:+6.72 |
| ETHUSDT | 1h | sign | 20 | BENCH+BB vs BENCH | 0,0011 | -0,000347 | 0,00254 | 0,00213 | 0,00128 | 0,0296 | 2021:+8.07;2022:+5.81;2023:+26.44;2024:+3.60 |
| ETHUSDT | 1h | sign | 20 | BENCH+ALL vs BENCH | 0,000839 | -0,00239 | 0,00407 | 0,000837 | 0,000995 | 0,0202 | 2021:-2.30;2022:+2.18;2023:+40.11;2024:-6.49 |
| BTCUSDT | 4h | absret | 1 | BENCH+EMA vs BENCH | 0,00398 | 0,000881 | 0,00708 | 8,98e-10 | 0,00232 | 0,00146 | 2021:+57.57;2022:+38.04;2023:+26.13;2024:+40.96 |
| BTCUSDT | 4h | absret | 1 | BENCH+RSI vs BENCH | 0,000584 | -0,00162 | 0,00279 | 0,00312 | 0,00462 | 2,8e-07 | 2021:-43.00;2022:+1.30;2023:+49.75;2024:+5.02 |
| BTCUSDT | 4h | absret | 1 | BENCH+BB vs BENCH | 0,00033 | -0,00166 | 0,00232 | 0,00717 | 0,00335 | 8,31e-05 | 2021:-28.16;2022:-18.57;2023:+25.49;2024:+32.18 |
| BTCUSDT | 4h | absret | 1 | BENCH+ADX vs BENCH | 0,00221 | -0,000802 | 0,00522 | 1,5e-06 | 0,0057 | 5,24e-07 | 2021:-33.20;2022:+27.88;2023:+57.96;2024:+27.22 |
| BTCUSDT | 4h | absret | 1 | BENCH+ALL vs BENCH | 0,0044 | 0,000155 | 0,00865 | 5,26e-12 | 0,00586 | 1,01e-06 | 2021:+32.27;2022:+8.20;2023:+66.60;2024:+67.00 |
| BTCUSDT | 4h | absret | 3 | BENCH+RSI vs BENCH | 0,000386 | -0,00165 | 0,00242 | 0,0322 | 0,00362 | 0,000386 | 2021:-42.91;2022:+6.67;2023:+38.39;2024:-0.87 |
| BTCUSDT | 4h | absret | 3 | BENCH+ADX vs BENCH | 0,000582 | -0,00253 | 0,0037 | 0,00733 | 0,00148 | 0,0458 | 2021:-42.72;2022:+42.94;2023:-4.79;2024:+27.99 |
| BTCUSDT | 4h | absret | 5 | BENCH+BB vs BENCH | 0,000694 | -0,00155 | 0,00294 | 0,0078 | 0,0018 | 0,0149 | 2021:-10.74;2022:-10.07;2023:+14.22;2024:+32.23 |
| BTCUSDT | 4h | absret | 20 | BENCH+RSI vs BENCH | 0,00131 | -0,000255 | 0,00287 | 0,0279 | 0,00512 | 0,000952 | 2021:-6.83;2022:+10.35;2023:+15.61;2024:+31.72 |
| ETHUSDT | 4h | absret | 1 | BENCH+EMA vs BENCH | 0,00389 | 0,00122 | 0,00655 | 2,12e-09 | 0,00173 | 0,00135 | 2021:+37.25;2022:+24.05;2023:+30.60;2024:+69.93 |
| ETHUSDT | 4h | absret | 1 | BENCH+ADX vs BENCH | 0,00234 | -0,000294 | 0,00497 | 2,58e-07 | 0,00189 | 0,00153 | 2021:-24.65;2022:+20.28;2023:+60.97;2024:+22.20 |
| ETHUSDT | 4h | absret | 3 | BENCH+ADX vs BENCH | 0,00109 | -0,00237 | 0,00455 | 0,000506 | 0,00362 | 0,000505 | 2021:+4.23;2022:-52.83;2023:+32.39;2024:+53.68 |
| SOLUSDT | 4h | absret | 3 | BENCH+RSI vs BENCH | 0,000865 | -0,00193 | 0,00366 | 0,00192 | 0,00316 | 0,000154 | 2022:+27.41;2023:+12.50;2024:-29.69 |
| SOLUSDT | 4h | absret | 3 | BENCH+ADX vs BENCH | 0,000562 | -0,00135 | 0,00248 | 0,0345 | 0,00366 | 0,000739 | 2022:-2.74;2023:+5.90;2024:+18.50 |
| BTCUSDT | 4h | rv | 1 | BENCH+EMA vs BENCH | 0,00396 | 0,000913 | 0,00701 | 1,23e-09 | 0,00246 | 0,00119 | 2021:+51.15;2022:+39.07;2023:+29.02;2024:+41.87 |
| BTCUSDT | 4h | rv | 1 | BENCH+RSI vs BENCH | 0,000497 | -0,00176 | 0,00276 | 0,00337 | 0,00466 | 2,95e-07 | 2021:-47.16;2022:+1.40;2023:+50.68;2024:+4.40 |
| BTCUSDT | 4h | rv | 1 | BENCH+BB vs BENCH | 0,000222 | -0,00185 | 0,0023 | 0,00745 | 0,00338 | 8,38e-05 | 2021:-31.75;2022:-20.05;2023:+25.91;2024:+32.40 |
| BTCUSDT | 4h | rv | 1 | BENCH+ADX vs BENCH | 0,00202 | -0,00104 | 0,00507 | 2,19e-06 | 0,00573 | 4,91e-07 | 2021:-41.06;2022:+28.03;2023:+58.56;2024:+26.22 |
| BTCUSDT | 4h | rv | 1 | BENCH+ALL vs BENCH | 0,00405 | -0,000227 | 0,00832 | 1,49e-11 | 0,00603 | 6,92e-07 | 2021:+18.70;2022:+3.94;2023:+68.02;2024:+68.42 |
| BTCUSDT | 4h | rv | 3 | BENCH+EMA vs BENCH | 0,00387 | -0,0013 | 0,00904 | 4,8e-08 | 0,00707 | 2,22e-05 | 2021:-2.17;2022:+67.83;2023:+15.28;2024:+89.18 |
| BTCUSDT | 4h | rv | 3 | BENCH+RSI vs BENCH | 0,00211 | -0,00177 | 0,00599 | 4,46e-05 | 0,00595 | 1,05e-05 | 2021:-92.75;2022:+0.38;2023:+83.76;2024:+49.92 |
| BTCUSDT | 4h | rv | 3 | BENCH+BB vs BENCH | 0,000661 | -0,00246 | 0,00378 | 0,00268 | 0,00369 | 0,00107 | 2021:-101.72;2022:-0.19;2023:+28.00;2024:+89.98 |
| BTCUSDT | 4h | rv | 3 | BENCH+ADX vs BENCH | 0,00558 | -0,00023 | 0,0114 | 2,23e-08 | 0,00983 | 1,64e-06 | 2021:-43.48;2022:+133.78;2023:+39.14;2024:+92.30 |
| BTCUSDT | 4h | rv | 3 | BENCH+ALL vs BENCH | 0,00723 | -6,38e-05 | 0,0145 | 4,5e-13 | 0,0128 | 3,29e-08 | 2021:-28.11;2022:+93.79;2023:+64.03;2024:+167.33 |
| BTCUSDT | 4h | rv | 5 | BENCH+EMA vs BENCH | 0,00257 | -0,0036 | 0,00874 | 5,82e-06 | 0,0103 | 6,46e-06 | 2021:-83.01;2022:+69.16;2023:+14.13;2024:+106.88 |
| BTCUSDT | 4h | rv | 5 | BENCH+RSI vs BENCH | 0,00311 | -0,00159 | 0,00782 | 3,39e-05 | 0,00765 | 6,7e-06 | 2021:-124.30;2022:+33.18;2023:+84.22;2024:+76.21 |
| BTCUSDT | 4h | rv | 5 | BENCH+BB vs BENCH | 0,00192 | -0,00202 | 0,00587 | 0,00012 | 0,00626 | 2,3e-05 | 2021:-132.97;2022:+41.05;2023:+41.68;2024:+100.83 |
| BTCUSDT | 4h | rv | 5 | BENCH+ADX vs BENCH | 0,00638 | -0,0014 | 0,0142 | 1,06e-06 | 0,0105 | 2,18e-05 | 2021:-40.78;2022:+181.87;2023:+12.65;2024:+130.03 |
| BTCUSDT | 4h | rv | 5 | BENCH+ALL vs BENCH | 0,00574 | -0,00365 | 0,0151 | 2,79e-10 | 0,0162 | 7,17e-08 | 2021:-149.86;2022:+120.11;2023:+41.73;2024:+224.81 |
| BTCUSDT | 4h | rv | 10 | BENCH+EMA vs BENCH | 0,0067 | -0,00147 | 0,0149 | 6,67e-07 | 0,0189 | 1,09e-07 | 2021:-149.98;2022:+164.41;2023:+42.16;2024:+241.40 |
| BTCUSDT | 4h | rv | 10 | BENCH+RSI vs BENCH | 0,00523 | -0,000581 | 0,011 | 2,86e-05 | 0,0101 | 2,34e-05 | 2021:-124.31;2022:+88.01;2023:+65.20;2024:+169.96 |
| BTCUSDT | 4h | rv | 10 | BENCH+MACD vs BENCH | 0,00329 | 0,00089 | 0,00569 | 0,000461 | 0,00286 | 0,025 | 2021:-25.39;2022:+25.60;2023:+41.01;2024:+88.86 |
| BTCUSDT | 4h | rv | 10 | BENCH+ADX vs BENCH | 0,0105 | -0,00151 | 0,0224 | 4,36e-06 | 0,0167 | 9,88e-06 | 2021:-18.15;2022:+300.55;2023:+23.10;2024:+179.25 |
| BTCUSDT | 4h | rv | 10 | BENCH+ALL vs BENCH | 0,00936 | -0,00449 | 0,0232 | 1,45e-08 | 0,0268 | 3,34e-08 | 2021:-239.97;2022:+257.60;2023:+50.39;2024:+354.83 |
| BTCUSDT | 4h | rv | 20 | BENCH+EMA vs BENCH | 0,00645 | -0,00704 | 0,0199 | 2,37e-06 | 0,0293 | 2,88e-09 | 2021:-209.08;2022:+298.81;2023:+28.01;2024:+181.82 |
| BTCUSDT | 4h | rv | 20 | BENCH+RSI vs BENCH | 0,00797 | -2,83e-05 | 0,016 | 7,81e-06 | 0,012 | 7,27e-06 | 2021:-130.38;2022:+174.67;2023:+69.22;2024:+266.24 |
| BTCUSDT | 4h | rv | 20 | BENCH+MACD vs BENCH | 0,0041 | 0,000384 | 0,00781 | 0,000297 | 0,00657 | 0,00095 | 2021:-29.95;2022:+63.07;2023:+73.49;2024:+3.13 |
| BTCUSDT | 4h | rv | 20 | BENCH+ADX vs BENCH | 0,0124 | -0,00489 | 0,0296 | 4,51e-05 | 0,0267 | 2,3e-06 | 2021:+31.19;2022:+271.02;2023:+80.61;2024:+139.67 |
| BTCUSDT | 4h | rv | 20 | BENCH+ALL vs BENCH | 0,00679 | -0,0146 | 0,0282 | 4,6e-07 | 0,0397 | 3e-09 | 2021:-302.20;2022:+265.19;2023:+54.95;2024:+324.21 |
| ETHUSDT | 4h | rv | 1 | BENCH+EMA vs BENCH | 0,00392 | 0,00116 | 0,00668 | 1,74e-09 | 0,00109 | 0,00364 | 2021:+33.94;2022:+16.27;2023:+38.88;2024:+72.35 |
| ETHUSDT | 4h | rv | 1 | BENCH+ADX vs BENCH | 0,00202 | -0,000849 | 0,00489 | 3,71e-07 | 0,00154 | 0,0031 | 2021:-42.53;2022:+19.85;2023:+64.34;2024:+22.52 |
| ETHUSDT | 4h | rv | 3 | BENCH+EMA vs BENCH | 0,00574 | 0,00192 | 0,00957 | 9,19e-10 | 0,0106 | 8,75e-08 | 2021:+60.55;2022:+25.04;2023:+40.59;2024:+135.13 |
| ETHUSDT | 4h | rv | 3 | BENCH+RSI vs BENCH | 0,00188 | -0,00177 | 0,00552 | 6,34e-06 | 0,00364 | 0,000471 | 2021:-79.56;2022:-8.79;2023:+33.91;2024:+113.49 |
| ETHUSDT | 4h | rv | 3 | BENCH+ADX vs BENCH | 0,005 | 0,000881 | 0,00913 | 5,78e-09 | 0,00844 | 3,42e-06 | 2021:-16.14;2022:+23.91;2023:+76.43;2024:+83.91 |
| ETHUSDT | 4h | rv | 3 | BENCH+ALL vs BENCH | 0,00718 | 0,00134 | 0,013 | 1,02e-13 | 0,0107 | 3,1e-08 | 2021:+57.96;2022:-14.01;2023:+63.65;2024:+211.09 |
| ETHUSDT | 4h | rv | 5 | BENCH+EMA vs BENCH | 0,00591 | 0,00125 | 0,0106 | 1,21e-08 | 0,0128 | 1,22e-07 | 2021:-12.31;2022:+52.56;2023:+53.76;2024:+148.55 |
| ETHUSDT | 4h | rv | 5 | BENCH+RSI vs BENCH | 0,00267 | -0,00207 | 0,0074 | 4e-06 | 0,00576 | 5,06e-05 | 2021:-105.90;2022:+5.08;2023:+33.23;2024:+159.42 |
| ETHUSDT | 4h | rv | 5 | BENCH+ADX vs BENCH | 0,00499 | -0,000465 | 0,0104 | 8,6e-07 | 0,0101 | 3,56e-05 | 2021:-20.24;2022:+6.44;2023:+75.47;2024:+97.23 |
| ETHUSDT | 4h | rv | 5 | BENCH+ALL vs BENCH | 0,00671 | -0,000553 | 0,014 | 5,59e-12 | 0,0144 | 6,35e-08 | 2021:-16.43;2022:-51.56;2023:+68.62;2024:+274.11 |
| ETHUSDT | 4h | rv | 10 | BENCH+EMA vs BENCH | 0,00593 | -0,000229 | 0,0121 | 6,38e-07 | 0,0191 | 3,3e-08 | 2021:-138.14;2022:+171.69;2023:+40.33;2024:+179.40 |
| ETHUSDT | 4h | rv | 10 | BENCH+RSI vs BENCH | 0,00367 | -0,00226 | 0,0096 | 1,06e-05 | 0,00415 | 0,000879 | 2021:-166.37;2022:+21.90;2023:+32.67;2024:+258.58 |
| ETHUSDT | 4h | rv | 10 | BENCH+MACD vs BENCH | 0,00191 | -0,000579 | 0,0044 | 0,00776 | 0,00724 | 0,000731 | 2021:-9.78;2022:+38.00;2023:+17.30;2024:+31.21 |
| ETHUSDT | 4h | rv | 10 | BENCH+ADX vs BENCH | 0,00624 | -0,00188 | 0,0144 | 1,26e-05 | 0,00963 | 0,00113 | 2021:+25.24;2022:+4.62;2023:+87.60;2024:+85.94 |
| ETHUSDT | 4h | rv | 10 | BENCH+ALL vs BENCH | 0,00831 | -0,00138 | 0,018 | 1,13e-09 | 0,0185 | 8,64e-07 | 2021:-90.34;2022:+50.98;2023:+92.07;2024:+256.74 |
| ETHUSDT | 4h | rv | 20 | BENCH+EMA vs BENCH | 0,00718 | -0,00105 | 0,0154 | 3,45e-06 | 0,0204 | 3,99e-06 | 2021:-112.03;2022:+318.98;2023:+26.73;2024:+133.64 |
| ETHUSDT | 4h | rv | 20 | BENCH+MACD vs BENCH | 0,00306 | -0,000735 | 0,00685 | 0,000747 | 0,0115 | 2,54e-05 | 2021:-27.81;2022:+95.37;2023:+35.11;2024:-1.14 |
| ETHUSDT | 4h | rv | 20 | BENCH+ADX vs BENCH | 0,00452 | -0,00623 | 0,0153 | 0,00053 | 0,00669 | 0,0169 | 2021:+160.62;2022:-65.94;2023:+82.48;2024:-78.02 |
| ETHUSDT | 4h | rv | 20 | BENCH+ALL vs BENCH | 0,00559 | -0,00724 | 0,0184 | 1,2e-06 | 0,0141 | 0,000127 | 2021:+22.15;2022:+57.29;2023:+61.25;2024:+70.53 |
| SOLUSDT | 4h | rv | 3 | BENCH+EMA vs BENCH | 0,00211 | -0,00399 | 0,0082 | 9,76e-05 | 0,00962 | 4,34e-09 | 2022:+84.89;2023:-98.48;2024:+132.69 |
| SOLUSDT | 4h | rv | 3 | BENCH+RSI vs BENCH | 0,0034 | -0,00147 | 0,00827 | 3,93e-06 | 0,00447 | 3,9e-06 | 2022:+15.89;2023:+39.97;2024:+50.03 |
| SOLUSDT | 4h | rv | 3 | BENCH+MACD vs BENCH | 0,00218 | -0,000147 | 0,00451 | 0,000666 | 0,00116 | 0,0265 | 2022:-5.84;2023:+26.40;2024:+54.10 |
| SOLUSDT | 4h | rv | 5 | BENCH+EMA vs BENCH | 0,00495 | -0,00156 | 0,0115 | 7,47e-05 | 0,0102 | 4,43e-08 | 2022:+190.79;2023:-130.78;2024:+167.25 |
| SOLUSDT | 4h | rv | 5 | BENCH+RSI vs BENCH | 0,00496 | -0,000137 | 0,0101 | 2,57e-06 | 0,00294 | 0,00014 | 2022:+18.78;2023:+47.31;2024:+99.90 |
| SOLUSDT | 4h | rv | 5 | BENCH+MACD vs BENCH | 0,00139 | -0,00107 | 0,00385 | 0,0105 | 0,00115 | 0,0373 | 2022:+3.08;2023:+5.54;2024:+45.26 |
| SOLUSDT | 4h | rv | 5 | BENCH+BB vs BENCH | 0,000614 | -0,00407 | 0,00529 | 0,00828 | 0,00146 | 0,0209 | 2022:+26.11;2023:-16.32;2024:+17.29 |
| SOLUSDT | 4h | rv | 5 | BENCH+ADX vs BENCH | 0,00164 | -0,0028 | 0,00607 | 0,00552 | 0,00602 | 0,000401 | 2022:-32.74;2023:+25.78;2024:+72.55 |
| SOLUSDT | 4h | rv | 5 | BENCH+ALL vs BENCH | 0,00019 | -0,00941 | 0,00979 | 5,04e-05 | 0,00963 | 3,38e-07 | 2022:+72.27;2023:-174.47;2024:+218.60 |
| SOLUSDT | 4h | rv | 10 | BENCH+EMA vs BENCH | 0,00899 | 0,000225 | 0,0177 | 1,99e-05 | 0,00847 | 1,1e-05 | 2022:+303.34;2023:-152.46;2024:+221.84 |
| SOLUSDT | 4h | rv | 10 | BENCH+ADX vs BENCH | 0,00342 | -0,00142 | 0,00825 | 0,00603 | 0,00632 | 0,00179 | 2022:-3.50;2023:+17.78;2024:+125.78 |
| SOLUSDT | 4h | rv | 10 | BENCH+ALL vs BENCH | 0,00452 | -0,00722 | 0,0163 | 7,64e-05 | 0,00743 | 2,36e-05 | 2022:+185.27;2023:-211.85;2024:+322.49 |
| SOLUSDT | 4h | rv | 20 | BENCH+EMA vs BENCH | 0,00956 | -0,0037 | 0,0228 | 0,000256 | 0,00424 | 0,00477 | 2022:+402.59;2023:-200.68;2024:+193.19 |
| SOLUSDT | 4h | rv | 20 | BENCH+MACD vs BENCH | 0,00118 | -0,000683 | 0,00305 | 0,0173 | 0,00248 | 0,00129 | 2022:+10.56;2023:-0.72;2024:+39.62 |
| SOLUSDT | 4h | rv | 20 | BENCH+ADX vs BENCH | 0,00241 | -0,00273 | 0,00755 | 0,0378 | 0,00671 | 0,00352 | 2022:-20.61;2023:-9.35;2024:+166.47 |
| SOLUSDT | 4h | rv | 20 | BENCH+ALL vs BENCH | 0,00131 | -0,0147 | 0,0173 | 0,0015 | 0,00327 | 0,00123 | 2022:+280.50;2023:-336.21;2024:+284.08 |
| BTCUSDT | 1d | absret | 1 | BENCH+BB vs BENCH | 0,00259 | -0,00455 | 0,00973 | 0,0368 | 0,00805 | 0,0147 | 2021:-4.92;2022:-72.67;2023:+101.94;2024:+66.21 |
| ETHUSDT | 1d | absret | 1 | BENCH+BB vs BENCH | 0,00882 | -0,00023 | 0,0179 | 0,000386 | 0,00335 | 0,0452 | 2021:-4.08;2022:-23.66;2023:+162.62;2024:+174.54 |
| BTCUSDT | 1d | rv | 1 | BENCH+BB vs BENCH | 0,00259 | -0,00455 | 0,00973 | 0,0368 | 0,00805 | 0,0147 | 2021:-4.93;2022:-72.69;2023:+101.93;2024:+66.20 |
| BTCUSDT | 1d | rv | 20 | BENCH+RSI vs BENCH | 0,00788 | -0,00713 | 0,0229 | 0,0455 | 0,0217 | 0,00108 | 2021:+226.77;2022:-115.13;2023:+114.51;2024:+214.75 |
| ETHUSDT | 1d | rv | 1 | BENCH+BB vs BENCH | 0,00882 | -0,00023 | 0,0179 | 0,000386 | 0,00335 | 0,0452 | 2021:-4.09;2022:-23.66;2023:+162.62;2024:+174.54 |
| ETHUSDT | 1d | rv | 3 | BENCH+RSI vs BENCH | 0,00796 | -0,00275 | 0,0187 | 0,00405 | 0,0117 | 0,0394 | 2021:-22.92;2022:-13.51;2023:+178.13;2024:+44.42 |
| ETHUSDT | 1d | rv | 10 | BENCH+MACD vs BENCH | 0,00944 | -0,00544 | 0,0243 | 0,0322 | 0,0328 | 0,00841 | 2021:-314.99;2022:+184.17;2023:+142.12;2024:+278.04 |
| ETHUSDT | 1d | rv | 20 | BENCH+MACD vs BENCH | 0,0253 | -0,000173 | 0,0508 | 0,00622 | 0,0463 | 0,0155 | 2021:-107.16;2022:+448.37;2023:+359.91;2024:-96.12 |


## 8. Experiment E — ökonomischer Nutzen nach Kosten
Long/Flat-Spot-Regeln, Signal zum Schlusskurs, Ausführung zur nächsten Eröffnung. Kosten je Seite (Gebühr + halber Spread + Slippage): niedrig 7,5+1+1 bp, Basis 10+2+3 bp, hoch 10+5+10 bp; SOL Spread/Slippage ×2. Timing-Alpha = Rendite der Regel minus passive Position mit gleichem mittlerem Exposure; p-Werte aus 500 Surrogaten je Nullmodell.


### Übersicht je Regel und Zeitebene (Median über 3 Assets) — Entwicklung

| Regel | Zeitebene | Median Sharpe brutto | Median Sharpe netto (Basis) | Median Sharpe Buy&Hold | Median Umschlag/Jahr | Median Exposure | Median Timing-Alpha p.a. | Netto-Timing-Alpha > 0 | Timing-Alpha p<0,05 vs M1 | Timing-Alpha p<0,05 vs M3 | Assets |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ADX_TREND | 15m | -0,0429 | -3,58 | 0,293 | 1.073 | 0,212 | -0,103 | 0 | 0 | 0 | 3 |
| ADX_TREND | 1d | 0,485 | 0,444 | 0,417 | 11,8 | 0,291 | 0,131 | 2 | 1 | 1 | 3 |
| ADX_TREND | 1h | 0,472 | -0,674 | 0,292 | 290 | 0,229 | 0,12 | 0 | 0 | 0 | 3 |
| ADX_TREND | 4h | 0,659 | 0,467 | 0,189 | 74,4 | 0,237 | 0,333 | 2 | 1 | 0 | 3 |
| ADX_TREND | 5m | 0,00843 | -9,21 | 0,239 | 3.148 | 0,204 | -0,0501 | 0 | 0 | 0 | 3 |
| BB_BREAKOUT | 15m | 0,0623 | -3,67 | 0,293 | 1.295 | 0,267 | -0,0734 | 0 | 0 | 0 | 3 |
| BB_BREAKOUT | 1d | 0,637 | 0,582 | 0,417 | 13,5 | 0,339 | 0,156 | 2 | 0 | 0 | 3 |
| BB_BREAKOUT | 1h | 0,93 | -0,23 | 0,292 | 317 | 0,285 | 0,306 | 1 | 2 | 2 | 3 |
| BB_BREAKOUT | 4h | 0,936 | 0,644 | 0,189 | 75,9 | 0,292 | 0,327 | 3 | 2 | 2 | 3 |
| BB_BREAKOUT | 5m | 0,592 | -9,99 | 0,239 | 3.881 | 0,26 | 0,253 | 0 | 1 | 1 | 3 |
| BB_MR | 15m | 0,578 | -2,63 | 0,293 | 1.325 | 0,264 | 0,414 | 0 | 1 | 1 | 3 |
| BB_MR | 1d | -0,27 | -0,303 | 0,417 | 12,1 | 0,27 | -0,208 | 1 | 0 | 0 | 3 |
| BB_MR | 1h | -0,185 | -1,1 | 0,292 | 330 | 0,28 | -0,299 | 0 | 0 | 0 | 3 |
| BB_MR | 4h | -0,665 | -0,886 | 0,189 | 74,4 | 0,273 | -0,542 | 0 | 0 | 0 | 3 |
| BB_MR | 5m | -0,182 | -8,26 | 0,239 | 3.939 | 0,256 | -0,232 | 0 | 1 | 1 | 3 |
| EMA_CROSS | 15m | 0,485 | -0,718 | 0,293 | 682 | 0,522 | 0,308 | 0 | 1 | 0 | 3 |
| EMA_CROSS | 1d | 0,729 | 0,718 | 0,417 | 5,39 | 0,519 | 0,293 | 2 | 1 | 0 | 3 |
| EMA_CROSS | 1h | 1,19 | 0,768 | 0,292 | 153 | 0,522 | 0,75 | 3 | 2 | 2 | 3 |
| EMA_CROSS | 4h | 0,748 | 0,661 | 0,189 | 39 | 0,508 | 0,409 | 3 | 2 | 1 | 3 |
| EMA_CROSS | 5m | 0,46 | -4,2 | 0,239 | 2.204 | 0,518 | 0,187 | 0 | 0 | 0 | 3 |
| EMA_TREND | 15m | 0,81 | -2,34 | 0,293 | 1.422 | 0,524 | 0,306 | 0 | 1 | 0 | 3 |
| EMA_TREND | 1d | 0,647 | 0,633 | 0,417 | 6,98 | 0,553 | 0,22 | 2 | 0 | 0 | 3 |
| EMA_TREND | 1h | 1,02 | 0,151 | 0,292 | 305 | 0,515 | 0,505 | 1 | 2 | 2 | 3 |
| EMA_TREND | 4h | 1,05 | 0,903 | 0,189 | 63,7 | 0,48 | 0,613 | 3 | 3 | 2 | 3 |
| EMA_TREND | 5m | 0,88 | -9,3 | 0,239 | 4.723 | 0,522 | 0,467 | 0 | 2 | 0 | 3 |
| MACD | 15m | 0,192 | -5,67 | 0,293 | 2.760 | 0,499 | 0,0115 | 0 | 0 | 0 | 3 |
| MACD | 1d | 0,741 | 0,674 | 0,417 | 24,7 | 0,538 | 0,207 | 3 | 0 | 0 | 3 |
| MACD | 1h | 0,711 | -0,526 | 0,292 | 662 | 0,5 | 0,534 | 0 | 1 | 1 | 3 |
| MACD | 4h | 0,411 | -0,0206 | 0,189 | 166 | 0,509 | 0,165 | 0 | 0 | 0 | 3 |
| MACD | 5m | 0,884 | -15 | 0,239 | 8.384 | 0,499 | 0,804 | 0 | 2 | 1 | 3 |
| RSI_MR | 15m | -0,35 | -0,797 | 0,293 | 238 | 0,495 | -0,366 | 0 | 0 | 0 | 3 |
| RSI_MR | 1d | -0,0471 | -0,0555 | 0,417 | 2,42 | 0,384 | -0,0387 | 1 | 0 | 0 | 3 |
| RSI_MR | 1h | -0,518 | -0,648 | 0,292 | 61,9 | 0,484 | -0,519 | 0 | 0 | 0 | 3 |
| RSI_MR | 4h | -0,322 | -0,354 | 0,189 | 15,6 | 0,491 | -0,575 | 0 | 0 | 0 | 3 |
| RSI_MR | 5m | 0,183 | -1,16 | 0,239 | 709 | 0,493 | 0,0223 | 0 | 0 | 0 | 3 |


### Übersicht je Regel und Zeitebene (Median über 3 Assets) — Validierung

| Regel | Zeitebene | Median Sharpe brutto | Median Sharpe netto (Basis) | Median Sharpe Buy&Hold | Median Umschlag/Jahr | Median Exposure | Median Timing-Alpha p.a. | Netto-Timing-Alpha > 0 | Timing-Alpha p<0,05 vs M1 | Timing-Alpha p<0,05 vs M3 | Assets |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ADX_TREND | 15m | 0,653 | -4,31 | 1,39 | 1.054 | 0,21 | 0,0358 | 0 | 0 | 0 | 3 |
| ADX_TREND | 1d | 0,404 | 0,361 | 0,889 | 5,66 | 0,318 | -0,0373 | 1 | 0 | 0 | 3 |
| ADX_TREND | 1h | 0,603 | -0,962 | 1,15 | 293 | 0,24 | 0,081 | 0 | 0 | 0 | 3 |
| ADX_TREND | 4h | 0,996 | 0,588 | 1,43 | 76,4 | 0,276 | 0,203 | 2 | 0 | 0 | 3 |
| ADX_TREND | 5m | 0,308 | -16 | 1,44 | 3.078 | 0,202 | -0,063 | 0 | 0 | 0 | 3 |
| BB_BREAKOUT | 15m | 1,03 | -5,67 | 1,39 | 1.341 | 0,267 | 0,113 | 0 | 0 | 0 | 3 |
| BB_BREAKOUT | 1d | 0,676 | 0,612 | 0,889 | 17 | 0,403 | 0,0688 | 2 | 0 | 0 | 3 |
| BB_BREAKOUT | 1h | 0,703 | -0,558 | 1,15 | 340 | 0,29 | 0,0519 | 0 | 0 | 0 | 3 |
| BB_BREAKOUT | 4h | 1,13 | 0,836 | 1,43 | 81,1 | 0,294 | 0,223 | 2 | 0 | 0 | 3 |
| BB_BREAKOUT | 5m | -0,149 | -19,2 | 1,44 | 3.926 | 0,258 | -0,224 | 0 | 0 | 0 | 3 |
| BB_MR | 15m | 0,801 | -5,52 | 1,39 | 1.365 | 0,268 | 0,0291 | 0 | 0 | 0 | 3 |
| BB_MR | 1d | -0,138 | -0,186 | 0,889 | 8,49 | 0,256 | -0,184 | 1 | 0 | 0 | 3 |
| BB_MR | 1h | 0,446 | -1,14 | 1,15 | 336 | 0,278 | 0,0442 | 0 | 0 | 0 | 3 |
| BB_MR | 4h | 0,587 | 0,112 | 1,43 | 81,1 | 0,249 | -0,0377 | 0 | 0 | 0 | 3 |
| BB_MR | 5m | 1,96 | -16 | 1,44 | 3.948 | 0,25 | 0,37 | 0 | 0 | 0 | 3 |
| EMA_CROSS | 15m | 1,34 | -1,31 | 1,39 | 701 | 0,513 | 0,138 | 0 | 0 | 0 | 3 |
| EMA_CROSS | 1d | 0,645 | 0,607 | 0,889 | 11,3 | 0,659 | -0,0294 | 1 | 0 | 0 | 3 |
| EMA_CROSS | 1h | 1,35 | 0,628 | 1,15 | 167 | 0,519 | 0,235 | 1 | 0 | 0 | 3 |
| EMA_CROSS | 4h | 1,27 | 1,09 | 1,43 | 41,7 | 0,544 | 0,0459 | 1 | 0 | 0 | 3 |
| EMA_CROSS | 5m | 1,21 | -6,89 | 1,44 | 2.183 | 0,515 | -0,037 | 0 | 0 | 0 | 3 |
| EMA_TREND | 15m | 1,45 | -4,28 | 1,39 | 1.468 | 0,525 | 0,193 | 0 | 0 | 0 | 3 |
| EMA_TREND | 1d | 0,97 | 0,96 | 0,889 | 14,2 | 0,806 | 0,0475 | 2 | 0 | 0 | 3 |
| EMA_TREND | 1h | 0,8 | -0,144 | 1,15 | 327 | 0,537 | -0,014 | 0 | 0 | 0 | 3 |
| EMA_TREND | 4h | 1,22 | 0,94 | 1,43 | 67,2 | 0,599 | 0,243 | 2 | 0 | 0 | 3 |
| EMA_TREND | 5m | 1,31 | -16,8 | 1,44 | 4.678 | 0,515 | 0,174 | 0 | 0 | 0 | 3 |
| MACD | 15m | 0,646 | -10,1 | 1,39 | 2.832 | 0,503 | -0,0423 | 0 | 0 | 0 | 3 |
| MACD | 1d | 0,839 | 0,697 | 0,889 | 34 | 0,512 | -0,246 | 1 | 0 | 0 | 3 |
| MACD | 1h | 0,868 | -1,74 | 1,15 | 670 | 0,495 | 0,0197 | 0 | 0 | 0 | 3 |
| MACD | 4h | 1,19 | 0,499 | 1,43 | 171 | 0,507 | 0,0711 | 1 | 0 | 0 | 3 |
| MACD | 5m | 0,76 | -31,5 | 1,44 | 8.526 | 0,5 | -0,134 | 0 | 0 | 0 | 3 |
| RSI_MR | 15m | 0,593 | -0,362 | 1,39 | 226 | 0,475 | -0,186 | 0 | 0 | 0 | 3 |
| RSI_MR | 1d | 0,76 | 0,741 | 0,889 | 5,66 | 0,45 | 0 | 1 | 0 | 0 | 3 |
| RSI_MR | 1h | 0,228 | -0,0434 | 1,15 | 66,2 | 0,447 | -0,227 | 0 | 0 | 0 | 3 |
| RSI_MR | 4h | 0,179 | 0,12 | 1,43 | 19,1 | 0,428 | -0,18 | 1 | 0 | 0 | 3 |
| RSI_MR | 5m | 1,16 | -1,76 | 1,44 | 689 | 0,487 | -0,00719 | 0 | 0 | 0 | 3 |


### Übersicht je Regel und Zeitebene (Median über 3 Assets) — Holdout

| Regel | Zeitebene | Median Sharpe brutto | Median Sharpe netto (Basis) | Median Sharpe Buy&Hold | Median Umschlag/Jahr | Median Exposure | Median Timing-Alpha p.a. | Netto-Timing-Alpha > 0 | Timing-Alpha p<0,05 vs M1 | Timing-Alpha p<0,05 vs M3 | Assets |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ADX_TREND | 15m | 0,0365 | -5,83 | -0,629 | 1.095 | 0,21 | 0,133 | 0 | 0 | 0 | 3 |
| ADX_TREND | 1d | 0,428 | 0,359 | -2,67 | 15,1 | 0,485 | 0,727 | 3 | 1 | 1 | 3 |
| ADX_TREND | 1h | -0,32 | -2 | -0,704 | 281 | 0,212 | 0,0388 | 0 | 0 | 0 | 3 |
| ADX_TREND | 4h | 0,00105 | -0,403 | -0,455 | 75,7 | 0,219 | -0,00633 | 1 | 0 | 0 | 3 |
| ADX_TREND | 5m | -0,384 | -16,7 | -0,576 | 3.142 | 0,207 | -0,0301 | 0 | 0 | 0 | 3 |
| BB_BREAKOUT | 15m | -0,348 | -6,63 | -0,629 | 1.288 | 0,259 | 0,00928 | 0 | 0 | 0 | 3 |
| BB_BREAKOUT | 1d | -0,573 | -0,678 | -2,67 | 15,1 | 0,371 | 0,443 | 3 | 0 | 0 | 3 |
| BB_BREAKOUT | 1h | 0,0218 | -1,61 | -0,704 | 312 | 0,26 | 0,184 | 0 | 0 | 0 | 3 |
| BB_BREAKOUT | 4h | -0,0641 | -0,673 | -0,455 | 84,2 | 0,276 | 0,0433 | 0 | 0 | 0 | 3 |
| BB_BREAKOUT | 5m | -0,554 | -17,9 | -0,576 | 3.781 | 0,258 | -0,0946 | 0 | 0 | 0 | 3 |
| BB_MR | 15m | -0,299 | -6,19 | -0,629 | 1.362 | 0,267 | 0,0217 | 0 | 0 | 0 | 3 |
| BB_MR | 1d | -2,37 | -2,43 | -2,67 | 11,3 | 0,505 | -0,347 | 0 | 0 | 0 | 3 |
| BB_MR | 1h | -0,675 | -2,23 | -0,704 | 337 | 0,289 | -0,114 | 0 | 0 | 0 | 3 |
| BB_MR | 4h | 0,0627 | -0,284 | -0,455 | 79,3 | 0,275 | 0,0131 | 1 | 0 | 0 | 3 |
| BB_MR | 5m | 0,377 | -16,4 | -0,576 | 3.982 | 0,261 | 0,191 | 0 | 0 | 0 | 3 |
| EMA_CROSS | 15m | 0,18 | -2,45 | -0,629 | 690 | 0,504 | 0,332 | 0 | 0 | 0 | 3 |
| EMA_CROSS | 1d | -0,363 | -0,402 | -2,67 | 7,53 | 0,66 | 0,766 | 3 | 3 | 3 | 3 |
| EMA_CROSS | 1h | -0,575 | -1,42 | -0,704 | 169 | 0,479 | -0,000361 | 0 | 0 | 0 | 3 |
| EMA_CROSS | 4h | 0,469 | 0,318 | -0,455 | 39 | 0,488 | 0,238 | 3 | 0 | 0 | 3 |
| EMA_CROSS | 5m | -0,242 | -8,36 | -0,576 | 2.143 | 0,506 | 0,148 | 0 | 0 | 0 | 3 |
| EMA_TREND | 15m | 0,155 | -5,21 | -0,629 | 1.407 | 0,479 | 0,264 | 0 | 0 | 0 | 3 |
| EMA_TREND | 1d | -0,442 | -0,477 | -2,67 | 7,53 | 0,691 | 0,638 | 3 | 2 | 3 | 3 |
| EMA_TREND | 1h | -0,601 | -2,25 | -0,704 | 343 | 0,453 | 0,0341 | 0 | 0 | 0 | 3 |
| EMA_TREND | 4h | 0,472 | -0,0162 | -0,455 | 75,7 | 0,49 | 0,271 | 3 | 0 | 0 | 3 |
| EMA_TREND | 5m | 0,469 | -15,5 | -0,576 | 4.326 | 0,504 | 0,439 | 0 | 0 | 0 | 3 |
| MACD | 15m | -0,667 | -11 | -0,629 | 2.762 | 0,502 | -0,0665 | 0 | 0 | 0 | 3 |
| MACD | 1d | -2,54 | -2,69 | -2,67 | 26,4 | 0,237 | -0,0667 | 1 | 0 | 0 | 3 |
| MACD | 1h | -0,0536 | -2,79 | -0,704 | 666 | 0,506 | 0,168 | 0 | 0 | 0 | 3 |
| MACD | 4h | -0,212 | -0,988 | -0,455 | 166 | 0,506 | 0,042 | 0 | 0 | 0 | 3 |
| MACD | 5m | -0,745 | -30,4 | -0,576 | 8.477 | 0,498 | -0,129 | 0 | 0 | 0 | 3 |
| RSI_MR | 15m | -0,178 | -1,15 | -0,629 | 245 | 0,507 | 0,116 | 0 | 0 | 0 | 3 |
| RSI_MR | 1d | 0 | 0 | -2,67 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| RSI_MR | 1h | -0,419 | -0,656 | -0,704 | 71 | 0,513 | 0,0864 | 0 | 0 | 0 | 3 |
| RSI_MR | 4h | -0,528 | -0,596 | -0,455 | 16,5 | 0,469 | -0,183 | 0 | 0 | 0 | 3 |
| RSI_MR | 5m | -0,959 | -3,6 | -0,576 | 705 | 0,512 | -0,278 | 0 | 0 | 0 | 3 |

Spalten der folgenden Tabellen: `exposure` mittlere Position (0–1); `turnover_per_year` Positionswechsel pro Jahr; `sharpe_*` annualisierte Sharpe-Ratio (brutto, netto bei niedrigen/Basis-/hohen Kosten, Buy & Hold); `ann_ret_net_base` annualisierte Log-Rendite netto; `max_dd_net_base` maximaler Drawdown in Log-Punkten; `timing_alpha_ann` annualisiertes Timing-Alpha brutto mit 95 %-HAC-Konfidenzintervall (`ci_lo`, `ci_hi`); `net_timing_alpha_base_ann` nach Basiskosten; `timing_alpha_ann_p_*` Monte-Carlo-p-Wert gegen das Nullmodell (einseitig), `q_*` BH-korrigiert über alle Regel-Serien-Kombinationen des Segments.


### Alle Regeln je Asset und Zeitebene — Entwicklung

| asset | timeframe | rule | exposure | turnover_per_year | sharpe_gross | sharpe_net_low | sharpe_net_base | sharpe_net_high | sharpe_buy_hold | ann_ret_net_base | max_dd_net_base | timing_alpha_ann | timing_alpha_ci_lo | timing_alpha_ci_hi | net_timing_alpha_base_ann | timing_alpha_ann_p_M1 | q_M1 | timing_alpha_ann_p_M2_L100 | q_M2_L100 | timing_alpha_ann_p_M3 | q_M3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 5m | ADX_TREND | 0,189 | 3.025 | -0,832 | -7,73 | -11,6 | -18,2 | 0,29 | -4,88 | 26,1 | -0,393 | -0,682 | -0,105 | -4,93 | 0,99 | 1 | 0,655 | 0,795 | 0,968 | 0,994 |
| ETHUSDT | 5m | ADX_TREND | 0,204 | 3.148 | 0,00843 | -5,87 | -9,21 | -15 | 0,224 | -4,72 | 25,2 | -0,0501 | -0,398 | 0,298 | -4,77 | 0,559 | 0,838 | 0,517 | 0,795 | 0,545 | 0,835 |
| SOLUSDT | 5m | ADX_TREND | 0,208 | 3.268 | 0,146 | -4,5 | -7,88 | -15,5 | 0,239 | -6,42 | 15,3 | 0,0368 | -0,823 | 0,897 | -6,5 | 0,451 | 0,74 | 0,351 | 0,795 | 0,469 | 0,77 |
| BTCUSDT | 5m | BB_BREAKOUT | 0,255 | 3.921 | -1,03 | -9,22 | -13,8 | -21,6 | 0,29 | -6,34 | 33,9 | -0,529 | -0,836 | -0,223 | -6,41 | 0,998 | 1 | 0,603 | 0,795 | 0,98 | 0,994 |
| ETHUSDT | 5m | BB_BREAKOUT | 0,26 | 3.881 | 0,592 | -6,16 | -9,99 | -16,7 | 0,224 | -5,5 | 29,3 | 0,253 | -0,12 | 0,626 | -5,57 | 0,132 | 0,384 | 0,585 | 0,795 | 0,18 | 0,472 |
| SOLUSDT | 5m | BB_BREAKOUT | 0,261 | 3.735 | 1,67 | -3,31 | -6,95 | -15,1 | 0,239 | -6,04 | 14,5 | 1,33 | 0,459 | 2,21 | -6,14 | 0,00599 | 0,0524 | 0,355 | 0,795 | 0,0319 | 0,223 |
| BTCUSDT | 5m | BB_MR | 0,25 | 4.013 | 1,2 | -5,54 | -9,36 | -16 | 0,29 | -5,34 | 28,6 | 0,611 | 0,273 | 0,948 | -5,41 | 0,002 | 0,0419 | 0,449 | 0,795 | 0,00599 | 0,21 |
| ETHUSDT | 5m | BB_MR | 0,256 | 3.939 | -0,214 | -5,11 | -7,9 | -12,9 | 0,224 | -6,07 | 33,3 | -0,232 | -0,732 | 0,269 | -6,14 | 0,872 | 1 | 0,517 | 0,795 | 0,79 | 0,994 |
| SOLUSDT | 5m | BB_MR | 0,269 | 3.876 | -0,182 | -4,85 | -8,26 | -15,9 | 0,239 | -7,92 | 18,9 | -0,278 | -1,18 | 0,624 | -8,03 | 0,723 | 0,96 | 0,615 | 0,795 | 0,689 | 0,915 |
| BTCUSDT | 5m | EMA_CROSS | 0,525 | 2.256 | -0,0919 | -3,72 | -5,8 | -9,49 | 0,29 | -3,44 | 18,4 | -0,192 | -0,549 | 0,165 | -3,58 | 0,818 | 1 | 0,327 | 0,795 | 0,818 | 0,994 |
| ETHUSDT | 5m | EMA_CROSS | 0,518 | 2.204 | 0,46 | -2,5 | -4,2 | -7,25 | 0,224 | -2,98 | 16,1 | 0,187 | -0,259 | 0,632 | -3,12 | 0,218 | 0,478 | 0,285 | 0,795 | 0,291 | 0,592 |
| SOLUSDT | 5m | EMA_CROSS | 0,489 | 2.042 | 0,555 | -1,59 | -3,17 | -6,83 | 0,239 | -3,48 | 8,35 | 0,417 | -0,578 | 1,41 | -3,67 | 0,226 | 0,478 | 0,251 | 0,795 | 0,253 | 0,563 |
| BTCUSDT | 5m | EMA_TREND | 0,525 | 4.944 | -0,145 | -8,29 | -12,9 | -20,8 | 0,29 | -7,5 | 40,1 | -0,221 | -0,591 | 0,148 | -7,64 | 0,87 | 1 | 0,0958 | 0,795 | 0,85 | 0,994 |
| ETHUSDT | 5m | EMA_TREND | 0,522 | 4.723 | 0,88 | -5,61 | -9,3 | -15,8 | 0,224 | -6,48 | 34,6 | 0,467 | 0,0151 | 0,919 | -6,62 | 0,0299 | 0,143 | 0,0499 | 0,681 | 0,0679 | 0,274 |
| SOLUSDT | 5m | EMA_TREND | 0,478 | 4.379 | 1,06 | -3,54 | -6,91 | -14,6 | 0,239 | -7,6 | 18,1 | 0,97 | -0,0193 | 1,96 | -7,79 | 0,0379 | 0,166 | 0,0399 | 0,681 | 0,0938 | 0,335 |
| BTCUSDT | 5m | MACD | 0,499 | 8.549 | 0,706 | -12,4 | -19,7 | -32,1 | 0,29 | -12,4 | 66,2 | 0,302 | -0,0375 | 0,643 | -12,5 | 0,0479 | 0,193 | 0,104 | 0,795 | 0,0679 | 0,274 |
| ETHUSDT | 5m | MACD | 0,497 | 8.383 | 1,95 | -8,85 | -15 | -25,5 | 0,224 | -11,1 | 59,5 | 1,3 | 0,874 | 1,72 | -11,3 | 0,002 | 0,0419 | 0,194 | 0,795 | 0,002 | 0,21 |
| SOLUSDT | 5m | MACD | 0,501 | 8.384 | 0,884 | -7,62 | -13,8 | -27,5 | 0,239 | -15,8 | 37,6 | 0,804 | -0,176 | 1,78 | -16 | 0,0519 | 0,202 | 0,319 | 0,795 | 0,172 | 0,472 |
| BTCUSDT | 5m | RSI_MR | 0,493 | 654 | 0,233 | -0,652 | -1,16 | -2,09 | 0,29 | -0,817 | 4,98 | 0,0337 | -0,319 | 0,386 | -0,947 | 0,441 | 0,735 | 0,667 | 0,795 | 0,415 | 0,709 |
| ETHUSDT | 5m | RSI_MR | 0,49 | 709 | -0,425 | -1,13 | -1,53 | -2,27 | 0,224 | -1,47 | 8,35 | -0,538 | -0,98 | -0,0958 | -1,6 | 0,992 | 1 | 0,982 | 0,982 | 0,956 | 0,994 |
| SOLUSDT | 5m | RSI_MR | 0,496 | 751 | 0,183 | -0,549 | -1,09 | -2,35 | 0,239 | -1,29 | 4,11 | 0,0223 | -0,972 | 1,02 | -1,48 | 0,485 | 0,77 | 0,669 | 0,795 | 0,503 | 0,8 |
| BTCUSDT | 15m | ADX_TREND | 0,198 | 1.028 | 0,279 | -2,28 | -3,75 | -6,35 | 0,294 | -1,44 | 7,67 | 0,0553 | -0,216 | 0,327 | -1,49 | 0,363 | 0,647 | 0,281 | 0,795 | 0,367 | 0,682 |
| ETHUSDT | 15m | ADX_TREND | 0,212 | 1.073 | -0,108 | -2,31 | -3,58 | -5,84 | 0,233 | -1,66 | 9,21 | -0,103 | -0,437 | 0,232 | -1,71 | 0,689 | 0,939 | 0,469 | 0,795 | 0,687 | 0,915 |
| SOLUSDT | 15m | ADX_TREND | 0,215 | 1.158 | -0,0429 | -1,73 | -2,97 | -5,84 | 0,293 | -2,35 | 5,6 | -0,135 | -0,961 | 0,691 | -2,45 | 0,597 | 0,858 | 0,453 | 0,795 | 0,619 | 0,877 |
| BTCUSDT | 15m | BB_BREAKOUT | 0,263 | 1.313 | -0,367 | -3,28 | -4,95 | -7,9 | 0,294 | -2,13 | 11,3 | -0,224 | -0,518 | 0,0704 | -2,19 | 0,914 | 1 | 0,373 | 0,795 | 0,882 | 0,994 |
| ETHUSDT | 15m | BB_BREAKOUT | 0,267 | 1.295 | 0,105 | -2,29 | -3,67 | -6,13 | 0,233 | -1,89 | 10,1 | -0,0122 | -0,364 | 0,339 | -1,95 | 0,539 | 0,832 | 0,475 | 0,795 | 0,567 | 0,835 |
| SOLUSDT | 15m | BB_BREAKOUT | 0,269 | 1.290 | 0,0623 | -1,67 | -2,95 | -5,91 | 0,293 | -2,53 | 6,21 | -0,0734 | -0,962 | 0,815 | -2,65 | 0,559 | 0,838 | 0,425 | 0,795 | 0,573 | 0,835 |
| BTCUSDT | 15m | BB_MR | 0,256 | 1.337 | 0,981 | -1,31 | -2,63 | -4,99 | 0,294 | -1,46 | 8,27 | 0,477 | 0,145 | 0,809 | -1,53 | 0,00399 | 0,0419 | 0,519 | 0,795 | 0,00798 | 0,21 |
| ETHUSDT | 15m | BB_MR | 0,264 | 1.325 | 0,168 | -1,69 | -2,76 | -4,68 | 0,233 | -1,87 | 10,6 | 0,0483 | -0,356 | 0,453 | -1,94 | 0,401 | 0,679 | 0,559 | 0,795 | 0,421 | 0,709 |
| SOLUSDT | 15m | BB_MR | 0,278 | 1.322 | 0,578 | -1,03 | -2,21 | -4,96 | 0,293 | -2,1 | 5,36 | 0,414 | -0,466 | 1,29 | -2,23 | 0,208 | 0,478 | 0,575 | 0,795 | 0,228 | 0,524 |
| BTCUSDT | 15m | EMA_CROSS | 0,522 | 694 | 0,442 | -0,734 | -1,41 | -2,64 | 0,294 | -0,794 | 4,91 | 0,114 | -0,231 | 0,458 | -0,927 | 0,275 | 0,546 | 0,202 | 0,795 | 0,279 | 0,592 |
| ETHUSDT | 15m | EMA_CROSS | 0,522 | 682 | 0,92 | -0,0301 | -0,58 | -1,57 | 0,233 | -0,395 | 3,22 | 0,498 | 0,0747 | 0,921 | -0,525 | 0,02 | 0,11 | 0,12 | 0,795 | 0,0559 | 0,274 |
| SOLUSDT | 15m | EMA_CROSS | 0,477 | 661 | 0,485 | -0,207 | -0,718 | -1,92 | 0,293 | -0,79 | 3,14 | 0,308 | -0,659 | 1,28 | -1,01 | 0,269 | 0,544 | 0,265 | 0,795 | 0,347 | 0,674 |
| BTCUSDT | 15m | EMA_TREND | 0,529 | 1.360 | 0,81 | -1,56 | -2,92 | -5,36 | 0,294 | -1,6 | 9 | 0,306 | -0,0432 | 0,655 | -1,73 | 0,0559 | 0,202 | 0,0399 | 0,681 | 0,0539 | 0,274 |
| ETHUSDT | 15m | EMA_TREND | 0,524 | 1.433 | 0,881 | -1,17 | -2,34 | -4,47 | 0,233 | -1,56 | 8,57 | 0,456 | 0,023 | 0,889 | -1,69 | 0,022 | 0,11 | 0,174 | 0,795 | 0,0679 | 0,274 |
| SOLUSDT | 15m | EMA_TREND | 0,48 | 1.422 | 0,367 | -1,1 | -2,18 | -4,7 | 0,293 | -2,44 | 6,02 | 0,182 | -0,813 | 1,18 | -2,66 | 0,357 | 0,647 | 0,355 | 0,795 | 0,375 | 0,682 |
| BTCUSDT | 15m | MACD | 0,499 | 2.768 | -0,198 | -4,74 | -7,33 | -11,9 | 0,294 | -4,27 | 22,8 | -0,242 | -0,572 | 0,0877 | -4,39 | 0,918 | 1 | 0,351 | 0,795 | 0,906 | 0,994 |
| ETHUSDT | 15m | MACD | 0,497 | 2.760 | 0,192 | -3,53 | -5,67 | -9,49 | 0,233 | -4,01 | 21,4 | 0,0115 | -0,392 | 0,415 | -4,13 | 0,491 | 0,77 | 0,537 | 0,795 | 0,519 | 0,813 |
| SOLUSDT | 15m | MACD | 0,499 | 2.707 | 0,423 | -2,38 | -4,44 | -9,19 | 0,293 | -4,94 | 11,8 | 0,235 | -0,715 | 1,18 | -5,18 | 0,299 | 0,582 | 0,415 | 0,795 | 0,393 | 0,688 |
| BTCUSDT | 15m | RSI_MR | 0,495 | 222 | -0,35 | -0,659 | -0,838 | -1,16 | 0,294 | -0,572 | 3,28 | -0,366 | -0,703 | -0,0283 | -0,699 | 0,974 | 1 | 0,81 | 0,868 | 0,954 | 0,994 |
| ETHUSDT | 15m | RSI_MR | 0,498 | 238 | -0,36 | -0,637 | -0,797 | -1,09 | 0,233 | -0,651 | 4,44 | -0,417 | -0,835 | 0,000507 | -0,775 | 0,958 | 1 | 0,547 | 0,795 | 0,928 | 0,994 |
| SOLUSDT | 15m | RSI_MR | 0,476 | 263 | 0,572 | 0,305 | 0,108 | -0,357 | 0,293 | 0,122 | 1,51 | 0,425 | -0,564 | 1,41 | -0,102 | 0,228 | 0,478 | 0,259 | 0,795 | 0,293 | 0,592 |
| BTCUSDT | 1h | ADX_TREND | 0,229 | 290 | 0,472 | -0,254 | -0,674 | -1,43 | 0,309 | -0,256 | 1,83 | 0,12 | -0,15 | 0,389 | -0,316 | 0,202 | 0,478 | 0,379 | 0,795 | 0,178 | 0,472 |
| ETHUSDT | 1h | ADX_TREND | 0,224 | 275 | 0,727 | 0,174 | -0,146 | -0,725 | 0,255 | -0,0689 | 0,858 | 0,285 | -0,052 | 0,622 | -0,127 | 0,0539 | 0,202 | 0,379 | 0,795 | 0,0958 | 0,335 |
| SOLUSDT | 1h | ADX_TREND | 0,23 | 308 | -0,17 | -0,607 | -0,93 | -1,69 | 0,292 | -0,752 | 2,2 | -0,242 | -1,07 | 0,591 | -0,857 | 0,699 | 0,94 | 0,407 | 0,795 | 0,667 | 0,909 |
| BTCUSDT | 1h | BB_BREAKOUT | 0,29 | 317 | 0,93 | 0,195 | -0,23 | -0,999 | 0,309 | -0,0943 | 1,42 | 0,306 | 0,0112 | 0,6 | -0,169 | 0,0439 | 0,184 | 0,285 | 0,795 | 0,0459 | 0,274 |
| ETHUSDT | 1h | BB_BREAKOUT | 0,285 | 300 | 1,44 | 0,876 | 0,549 | -0,0466 | 0,255 | 0,277 | 0,693 | 0,653 | 0,301 | 1 | 0,202 | 0,002 | 0,0419 | 0,238 | 0,795 | 0,00798 | 0,21 |
| SOLUSDT | 1h | BB_BREAKOUT | 0,272 | 327 | -0,0661 | -0,517 | -0,85 | -1,63 | 0,292 | -0,71 | 1,97 | -0,179 | -1,07 | 0,708 | -0,834 | 0,641 | 0,897 | 0,369 | 0,795 | 0,601 | 0,864 |
| BTCUSDT | 1h | BB_MR | 0,276 | 335 | -0,15 | -0,752 | -1,1 | -1,73 | 0,309 | -0,582 | 3,72 | -0,151 | -0,476 | 0,174 | -0,653 | 0,836 | 1 | 0,766 | 0,847 | 0,866 | 0,994 |
| ETHUSDT | 1h | BB_MR | 0,28 | 325 | -0,753 | -1,23 | -1,5 | -1,99 | 0,255 | -0,977 | 5,68 | -0,564 | -0,97 | -0,157 | -1,05 | 0,994 | 1 | 0,888 | 0,914 | 0,984 | 0,994 |
| SOLUSDT | 1h | BB_MR | 0,294 | 330 | -0,185 | -0,608 | -0,921 | -1,65 | 0,292 | -0,827 | 3,01 | -0,299 | -1,18 | 0,581 | -0,96 | 0,745 | 0,977 | 0,687 | 0,795 | 0,719 | 0,943 |
| BTCUSDT | 1h | EMA_CROSS | 0,526 | 150 | 1,19 | 0,923 | 0,768 | 0,485 | 0,309 | 0,41 | 1,17 | 0,499 | 0,167 | 0,831 | 0,273 | 0,00399 | 0,0419 | 0,106 | 0,795 | 0,02 | 0,223 |
| ETHUSDT | 1h | EMA_CROSS | 0,522 | 153 | 1,33 | 1,11 | 0,985 | 0,756 | 0,255 | 0,658 | 1,01 | 0,75 | 0,339 | 1,16 | 0,521 | 0,002 | 0,0419 | 0,0519 | 0,681 | 0,016 | 0,223 |
| SOLUSDT | 1h | EMA_CROSS | 0,479 | 154 | 0,912 | 0,749 | 0,628 | 0,345 | 0,292 | 0,682 | 0,948 | 0,773 | -0,169 | 1,71 | 0,465 | 0,0659 | 0,229 | 0,22 | 0,795 | 0,108 | 0,349 |
| BTCUSDT | 1h | EMA_TREND | 0,516 | 304 | 1,02 | 0,471 | 0,151 | -0,428 | 0,309 | 0,0791 | 1,49 | 0,401 | 0,0608 | 0,741 | -0,0545 | 0,00399 | 0,0419 | 0,0359 | 0,681 | 0,0259 | 0,223 |
| ETHUSDT | 1h | EMA_TREND | 0,515 | 305 | 1,14 | 0,707 | 0,453 | -0,00736 | 0,255 | 0,3 | 1,25 | 0,623 | 0,206 | 1,04 | 0,165 | 0,00399 | 0,0419 | 0,0419 | 0,681 | 0,016 | 0,223 |
| SOLUSDT | 1h | EMA_TREND | 0,473 | 335 | 0,662 | 0,307 | 0,0456 | -0,569 | 0,292 | 0,0496 | 1,59 | 0,505 | -0,468 | 1,48 | -0,165 | 0,158 | 0,419 | 0,16 | 0,795 | 0,228 | 0,524 |
| BTCUSDT | 1h | MACD | 0,501 | 671 | 0,534 | -0,601 | -1,26 | -2,44 | 0,309 | -0,707 | 4,29 | 0,17 | -0,156 | 0,496 | -0,837 | 0,16 | 0,419 | 0,275 | 0,795 | 0,144 | 0,419 |
| ETHUSDT | 1h | MACD | 0,5 | 658 | 1,14 | 0,218 | -0,316 | -1,28 | 0,255 | -0,214 | 1,88 | 0,643 | 0,241 | 1,04 | -0,345 | 0,00599 | 0,0524 | 0,216 | 0,795 | 0,0259 | 0,223 |
| SOLUSDT | 1h | MACD | 0,5 | 662 | 0,711 | -0,000489 | -0,526 | -1,76 | 0,292 | -0,563 | 2,98 | 0,534 | -0,39 | 1,46 | -0,79 | 0,144 | 0,408 | 0,361 | 0,795 | 0,18 | 0,472 |
| BTCUSDT | 1h | RSI_MR | 0,484 | 61,9 | -0,372 | -0,463 | -0,516 | -0,612 | 0,309 | -0,333 | 2,41 | -0,366 | -0,701 | -0,0307 | -0,458 | 0,98 | 1 | 0,796 | 0,862 | 0,968 | 0,994 |
| ETHUSDT | 1h | RSI_MR | 0,473 | 66 | -0,518 | -0,6 | -0,648 | -0,734 | 0,255 | -0,495 | 3,47 | -0,519 | -0,933 | -0,106 | -0,619 | 0,982 | 1 | 0,725 | 0,809 | 0,962 | 0,994 |
| SOLUSDT | 1h | RSI_MR | 0,512 | 56,5 | -0,707 | -0,766 | -0,81 | -0,914 | 0,292 | -0,882 | 2,78 | -1 | -1,95 | -0,048 | -1,11 | 0,976 | 1 | 0,864 | 0,899 | 0,93 | 0,994 |
| BTCUSDT | 4h | ADX_TREND | 0,237 | 74,4 | 0,232 | 0,0327 | -0,0828 | -0,292 | 0,166 | -0,0293 | 0,778 | 0,0514 | -0,222 | 0,325 | -0,0602 | 0,349 | 0,647 | 0,689 | 0,795 | 0,341 | 0,674 |
| ETHUSDT | 4h | ADX_TREND | 0,234 | 74 | 1,08 | 0,924 | 0,834 | 0,669 | 0,189 | 0,376 | 0,635 | 0,444 | 0,131 | 0,756 | 0,333 | 0,012 | 0,0838 | 0,0998 | 0,795 | 0,0679 | 0,274 |
| SOLUSDT | 4h | ADX_TREND | 0,246 | 75,3 | 0,659 | 0,549 | 0,467 | 0,275 | 0,505 | 0,366 | 1,01 | 0,333 | -0,454 | 1,12 | 0,182 | 0,222 | 0,478 | 0,413 | 0,795 | 0,293 | 0,592 |
| BTCUSDT | 4h | BB_BREAKOUT | 0,29 | 75,9 | 0,936 | 0,751 | 0,644 | 0,449 | 0,166 | 0,251 | 0,414 | 0,327 | 0,0465 | 0,608 | 0,213 | 0,018 | 0,11 | 0,449 | 0,795 | 0,022 | 0,223 |
| ETHUSDT | 4h | BB_BREAKOUT | 0,308 | 75,9 | 1,16 | 1,03 | 0,947 | 0,802 | 0,189 | 0,497 | 0,624 | 0,554 | 0,181 | 0,926 | 0,44 | 0,00798 | 0,0645 | 0,17 | 0,795 | 0,0279 | 0,223 |
| SOLUSDT | 4h | BB_BREAKOUT | 0,292 | 78,6 | 0,481 | 0,375 | 0,296 | 0,11 | 0,505 | 0,25 | 0,877 | 0,188 | -0,638 | 1,01 | 0,0313 | 0,339 | 0,647 | 0,515 | 0,795 | 0,383 | 0,682 |
| BTCUSDT | 4h | BB_MR | 0,288 | 74,4 | -0,665 | -0,805 | -0,886 | -1,03 | 0,166 | -0,446 | 2,6 | -0,372 | -0,689 | -0,0544 | -0,483 | 0,998 | 1 | 0,647 | 0,795 | 0,988 | 0,994 |
| ETHUSDT | 4h | BB_MR | 0,273 | 73,6 | -0,948 | -1,06 | -1,12 | -1,24 | 0,189 | -0,712 | 4,03 | -0,652 | -1,05 | -0,25 | -0,762 | 1 | 1 | 0,711 | 0,809 | 0,994 | 0,994 |
| SOLUSDT | 4h | BB_MR | 0,269 | 74,8 | -0,421 | -0,527 | -0,606 | -0,79 | 0,505 | -0,49 | 2,48 | -0,542 | -1,48 | 0,396 | -0,692 | 0,862 | 1 | 0,635 | 0,795 | 0,796 | 0,994 |
| BTCUSDT | 4h | EMA_CROSS | 0,508 | 40,9 | 0,611 | 0,535 | 0,491 | 0,411 | 0,166 | 0,251 | 0,961 | 0,247 | -0,0806 | 0,574 | 0,185 | 0,0699 | 0,229 | 0,303 | 0,795 | 0,0319 | 0,223 |
| ETHUSDT | 4h | EMA_CROSS | 0,509 | 39 | 0,748 | 0,693 | 0,661 | 0,603 | 0,189 | 0,445 | 1,28 | 0,409 | -0,008 | 0,827 | 0,351 | 0,0379 | 0,166 | 0,335 | 0,795 | 0,0639 | 0,274 |
| SOLUSDT | 4h | EMA_CROSS | 0,491 | 38,8 | 1,24 | 1,2 | 1,17 | 1,1 | 0,505 | 1,28 | 1,09 | 0,985 | 0,0651 | 1,9 | 0,907 | 0,022 | 0,11 | 0,164 | 0,795 | 0,0818 | 0,307 |
| BTCUSDT | 4h | EMA_TREND | 0,48 | 63 | 0,876 | 0,763 | 0,697 | 0,578 | 0,166 | 0,368 | 1,26 | 0,4 | 0,0661 | 0,734 | 0,306 | 0,012 | 0,0838 | 0,0798 | 0,795 | 0,00998 | 0,21 |
| ETHUSDT | 4h | EMA_TREND | 0,502 | 63,7 | 1,05 | 0,955 | 0,903 | 0,808 | 0,189 | 0,61 | 0,996 | 0,613 | 0,18 | 1,04 | 0,517 | 0,00399 | 0,0419 | 0,0319 | 0,681 | 0,018 | 0,223 |
| SOLUSDT | 4h | EMA_TREND | 0,459 | 67,2 | 1,26 | 1,19 | 1,14 | 1,01 | 0,505 | 1,25 | 1,39 | 1,04 | 0,0864 | 2 | 0,908 | 0,02 | 0,11 | 0,0459 | 0,681 | 0,0639 | 0,274 |
| BTCUSDT | 4h | MACD | 0,506 | 166 | 0,439 | 0,139 | -0,0346 | -0,35 | 0,166 | -0,0182 | 1,58 | 0,165 | -0,137 | 0,468 | -0,0841 | 0,154 | 0,419 | 0,491 | 0,795 | 0,14 | 0,419 |
| ETHUSDT | 4h | MACD | 0,51 | 165 | 0,411 | 0,174 | 0,0374 | -0,211 | 0,189 | 0,0249 | 1,76 | 0,179 | -0,21 | 0,567 | -0,0696 | 0,186 | 0,453 | 0,621 | 0,795 | 0,212 | 0,524 |
| SOLUSDT | 4h | MACD | 0,509 | 172 | 0,31 | 0,12 | -0,0206 | -0,351 | 0,505 | -0,0215 | 1,82 | -0,0595 | -0,99 | 0,871 | -0,403 | 0,567 | 0,838 | 0,689 | 0,795 | 0,557 | 0,835 |
| BTCUSDT | 4h | RSI_MR | 0,491 | 19,1 | -0,285 | -0,316 | -0,334 | -0,366 | 0,166 | -0,197 | 1,88 | -0,232 | -0,56 | 0,0951 | -0,261 | 0,914 | 1 | 0,667 | 0,795 | 0,964 | 0,994 |
| ETHUSDT | 4h | RSI_MR | 0,494 | 15,5 | -0,701 | -0,723 | -0,735 | -0,758 | 0,189 | -0,507 | 3,77 | -0,575 | -1 | -0,15 | -0,599 | 1 | 1 | 0,906 | 0,924 | 0,97 | 0,994 |
| SOLUSDT | 4h | RSI_MR | 0,478 | 15,6 | -0,322 | -0,34 | -0,354 | -0,386 | 0,505 | -0,345 | 2,02 | -0,673 | -1,61 | 0,26 | -0,704 | 0,93 | 1 | 0,792 | 0,862 | 0,826 | 0,994 |
| BTCUSDT | 1d | ADX_TREND | 0,311 | 11,8 | 1,31 | 1,28 | 1,26 | 1,23 | 0,417 | 0,497 | 0,341 | 0,417 | 0,0857 | 0,748 | 0,399 | 0,00399 | 0,0419 | 0,13 | 0,795 | 0,0339 | 0,223 |
| ETHUSDT | 1d | ADX_TREND | 0,291 | 16,1 | 0,485 | 0,459 | 0,444 | 0,416 | 0,532 | 0,258 | 0,637 | 0,131 | -0,329 | 0,591 | 0,107 | 0,25 | 0,514 | 0,501 | 0,795 | 0,257 | 0,563 |
| SOLUSDT | 1d | ADX_TREND | 0,048 | 5,39 | -1,9 | -1,92 | -1,94 | -1,98 | -2,74 | -0,542 | 0,402 | -0,362 | -0,962 | 0,239 | -0,372 | 0,661 | 0,913 | 0,848 | 0,891 | 0,635 | 0,877 |
| BTCUSDT | 1d | BB_BREAKOUT | 0,343 | 15 | 0,637 | 0,602 | 0,582 | 0,546 | 0,417 | 0,241 | 0,997 | 0,156 | -0,208 | 0,52 | 0,133 | 0,186 | 0,453 | 0,649 | 0,795 | 0,218 | 0,524 |
| ETHUSDT | 1d | BB_BREAKOUT | 0,339 | 13,4 | 0,798 | 0,775 | 0,762 | 0,738 | 0,532 | 0,424 | 0,515 | 0,268 | -0,134 | 0,671 | 0,248 | 0,124 | 0,371 | 0,581 | 0,795 | 0,136 | 0,419 |
| SOLUSDT | 1d | BB_BREAKOUT | 0,0849 | 13,5 | -3,32 | -3,35 | -3,38 | -3,44 | -2,74 | -1,21 | 0,895 | -0,879 | -1,53 | -0,232 | -0,906 | 0,824 | 1 | 0,964 | 0,973 | 0,872 | 0,994 |
| BTCUSDT | 1d | BB_MR | 0,251 | 10,7 | -0,27 | -0,291 | -0,303 | -0,325 | 0,417 | -0,145 | 0,758 | -0,208 | -0,541 | 0,125 | -0,224 | 0,92 | 1 | 0,627 | 0,795 | 0,886 | 0,994 |
| ETHUSDT | 1d | BB_MR | 0,27 | 12,6 | 0,331 | 0,308 | 0,294 | 0,27 | 0,532 | 0,149 | 0,873 | 0,0287 | -0,386 | 0,443 | 0,0098 | 0,473 | 0,764 | 0,263 | 0,795 | 0,483 | 0,78 |
| SOLUSDT | 1d | BB_MR | 0,45 | 12,1 | -2,09 | -2,1 | -2,11 | -2,13 | -2,74 | -2,26 | 1,79 | -0,643 | -1,52 | 0,238 | -0,667 | 0,866 | 1 | 0,717 | 0,809 | 0,858 | 0,994 |
| BTCUSDT | 1d | EMA_CROSS | 0,519 | 5,37 | 1 | 0,99 | 0,984 | 0,974 | 0,417 | 0,518 | 0,729 | 0,363 | 0,0265 | 0,699 | 0,354 | 0,018 | 0,11 | 0,176 | 0,795 | 0,0579 | 0,274 |
| ETHUSDT | 1d | EMA_CROSS | 0,567 | 5,9 | 0,729 | 0,722 | 0,718 | 0,711 | 0,532 | 0,578 | 1 | 0,293 | -0,156 | 0,743 | 0,285 | 0,11 | 0,349 | 0,331 | 0,795 | 0,0798 | 0,307 |
| SOLUSDT | 1d | EMA_CROSS | 0,0959 | 5,39 | -2,66 | -2,68 | -2,69 | -2,72 | -2,74 | -0,78 | 0,579 | -0,43 | -1,09 | 0,227 | -0,44 | 0,575 | 0,838 | 0,818 | 0,868 | 0,571 | 0,835 |
| BTCUSDT | 1d | EMA_TREND | 0,567 | 8,05 | 0,773 | 0,759 | 0,751 | 0,736 | 0,417 | 0,399 | 0,805 | 0,233 | -0,125 | 0,591 | 0,221 | 0,0699 | 0,229 | 0,259 | 0,795 | 0,106 | 0,349 |
| ETHUSDT | 1d | EMA_TREND | 0,553 | 6,98 | 0,647 | 0,638 | 0,633 | 0,624 | 0,532 | 0,495 | 1,35 | 0,22 | -0,302 | 0,741 | 0,209 | 0,116 | 0,358 | 0,251 | 0,795 | 0,11 | 0,349 |
| SOLUSDT | 1d | EMA_TREND | 0,0111 | 2,7 | -1,75 | -1,77 | -1,78 | -1,8 | -2,74 | -0,265 | 0,196 | -0,22 | -0,637 | 0,197 | -0,226 | 0,401 | 0,679 | 0,661 | 0,795 | 0,425 | 0,709 |
| BTCUSDT | 1d | MACD | 0,533 | 24,7 | 0,767 | 0,719 | 0,691 | 0,64 | 0,417 | 0,338 | 0,784 | 0,207 | -0,117 | 0,531 | 0,17 | 0,178 | 0,453 | 0,565 | 0,795 | 0,198 | 0,506 |
| ETHUSDT | 1d | MACD | 0,538 | 27,9 | 0,741 | 0,699 | 0,674 | 0,63 | 0,532 | 0,425 | 0,759 | 0,188 | -0,255 | 0,631 | 0,146 | 0,226 | 0,478 | 0,659 | 0,795 | 0,23 | 0,524 |
| SOLUSDT | 1d | MACD | 0,609 | 21,6 | -2,3 | -2,33 | -2,36 | -2,41 | -2,74 | -1,93 | 1,43 | 0,269 | -0,845 | 1,38 | 0,226 | 0,391 | 0,679 | 0,473 | 0,795 | 0,377 | 0,682 |
| BTCUSDT | 1d | RSI_MR | 0,384 | 2,42 | -0,0471 | -0,0524 | -0,0555 | -0,0612 | 0,417 | -0,0238 | 0,701 | -0,141 | -0,477 | 0,195 | -0,145 | 0,826 | 1 | 0,641 | 0,795 | 0,838 | 0,994 |
| ETHUSDT | 1d | RSI_MR | 0,278 | 2,95 | 0,233 | 0,227 | 0,223 | 0,217 | 0,532 | 0,101 | 0,882 | -0,0387 | -0,459 | 0,382 | -0,0431 | 0,617 | 0,875 | 0,481 | 0,795 | 0,631 | 0,877 |
| SOLUSDT | 1d | RSI_MR | 0,863 | 1,35 | -2,1 | -2,1 | -2,1 | -2,1 | -2,74 | -2,58 | 1,94 | 0,482 | -0,139 | 1,1 | 0,479 | 0,357 | 0,647 | 0,166 | 0,795 | 0,353 | 0,674 |


### Alle Regeln je Asset und Zeitebene — Validierung

| asset | timeframe | rule | exposure | turnover_per_year | sharpe_gross | sharpe_net_low | sharpe_net_base | sharpe_net_high | sharpe_buy_hold | ann_ret_net_base | max_dd_net_base | timing_alpha_ann | timing_alpha_ci_lo | timing_alpha_ci_hi | net_timing_alpha_base_ann | timing_alpha_ann_p_M1 | q_M1 | timing_alpha_ann_p_M2_L100 | q_M2_L100 | timing_alpha_ann_p_M3 | q_M3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 5m | ADX_TREND | 0,202 | 3.138 | 0,448 | -11,3 | -17,5 | -27,1 | 1,76 | -4,6 | 9,17 | -0,063 | -0,356 | 0,23 | -4,77 | 0,583 | 0,785 | 0,142 | 0,86 | 0,561 | 0,775 |
| ETHUSDT | 5m | ADX_TREND | 0,203 | 3.078 | 0,308 | -10,3 | -16 | -25,1 | 0,898 | -4,53 | 9,05 | -0,0199 | -0,35 | 0,31 | -4,64 | 0,539 | 0,775 | 0,477 | 0,86 | 0,519 | 0,763 |
| SOLUSDT | 5m | ADX_TREND | 0,194 | 3.068 | -0,264 | -7,55 | -12,7 | -23,5 | 1,44 | -6,26 | 12,8 | -0,403 | -0,97 | 0,165 | -6,54 | 0,8 | 0,832 | 0,749 | 0,899 | 0,707 | 0,806 |
| BTCUSDT | 5m | BB_BREAKOUT | 0,258 | 3.941 | 0,379 | -13,1 | -20,2 | -31,1 | 1,76 | -5,81 | 11,6 | -0,12 | -0,425 | 0,185 | -6,03 | 0,675 | 0,805 | 0,0699 | 0,86 | 0,639 | 0,806 |
| ETHUSDT | 5m | BB_BREAKOUT | 0,255 | 3.926 | -0,318 | -12,6 | -19,2 | -29,6 | 0,898 | -5,98 | 12 | -0,224 | -0,573 | 0,125 | -6,11 | 0,711 | 0,813 | 0,946 | 0,98 | 0,737 | 0,806 |
| SOLUSDT | 5m | BB_BREAKOUT | 0,258 | 3.918 | -0,149 | -8,54 | -14,5 | -26,9 | 1,44 | -7,92 | 16 | -0,447 | -1,04 | 0,146 | -8,28 | 0,816 | 0,832 | 1 | 1 | 0,725 | 0,806 |
| BTCUSDT | 5m | BB_MR | 0,242 | 3.881 | 1,96 | -10,3 | -17 | -27,5 | 1,76 | -5,24 | 10,5 | 0,37 | 0,0566 | 0,683 | -5,45 | 0,114 | 0,771 | 0,802 | 0,906 | 0,108 | 0,763 |
| ETHUSDT | 5m | BB_MR | 0,25 | 3.948 | 0,365 | -10,2 | -16 | -25,5 | 0,898 | -5,79 | 11,6 | 0,000717 | -0,375 | 0,376 | -5,92 | 0,491 | 0,771 | 0,275 | 0,86 | 0,477 | 0,763 |
| SOLUSDT | 5m | BB_MR | 0,253 | 3.952 | 2,01 | -5,63 | -11,1 | -22,8 | 1,44 | -6,71 | 13,4 | 0,829 | 0,242 | 1,42 | -7,07 | 0,0619 | 0,771 | 0,02 | 0,86 | 0,126 | 0,763 |
| BTCUSDT | 5m | EMA_CROSS | 0,522 | 2.266 | 1,21 | -5,04 | -8,55 | -14,5 | 1,76 | -2,98 | 6,06 | -0,037 | -0,368 | 0,293 | -3,44 | 0,529 | 0,771 | 0,224 | 0,86 | 0,511 | 0,763 |
| ETHUSDT | 5m | EMA_CROSS | 0,515 | 2.183 | 1,66 | -3,8 | -6,89 | -12,2 | 0,898 | -2,65 | 5,38 | 0,367 | -0,0161 | 0,75 | -2,91 | 0,184 | 0,771 | 0,204 | 0,86 | 0,192 | 0,763 |
| SOLUSDT | 5m | EMA_CROSS | 0,51 | 2.149 | 0,99 | -2,63 | -5,27 | -11,2 | 1,44 | -3,62 | 7,77 | -0,0509 | -0,698 | 0,596 | -4,35 | 0,501 | 0,771 | 0,589 | 0,86 | 0,539 | 0,763 |
| BTCUSDT | 5m | EMA_TREND | 0,532 | 4.789 | 1,5 | -11,5 | -18,6 | -29,8 | 1,76 | -6,67 | 13,3 | 0,0558 | -0,276 | 0,387 | -7,13 | 0,405 | 0,771 | 0,0439 | 0,86 | 0,405 | 0,763 |
| ETHUSDT | 5m | EMA_TREND | 0,515 | 4.678 | 1,19 | -10,4 | -16,8 | -27,2 | 0,898 | -6,57 | 13,1 | 0,19 | -0,198 | 0,578 | -6,83 | 0,315 | 0,771 | 0,403 | 0,86 | 0,313 | 0,763 |
| SOLUSDT | 5m | EMA_TREND | 0,509 | 4.658 | 1,31 | -6,46 | -12 | -24,1 | 1,44 | -8,42 | 17,1 | 0,174 | -0,472 | 0,82 | -9,14 | 0,355 | 0,771 | 0,441 | 0,86 | 0,411 | 0,763 |
| BTCUSDT | 5m | MACD | 0,498 | 8.526 | 1,34 | -22 | -34,1 | -51,7 | 1,76 | -12,3 | 24,6 | 0,0223 | -0,297 | 0,342 | -12,8 | 0,471 | 0,771 | 0,617 | 0,86 | 0,463 | 0,763 |
| ETHUSDT | 5m | MACD | 0,5 | 8.520 | 0,314 | -20,5 | -31,5 | -48,3 | 0,898 | -12,7 | 25,3 | -0,134 | -0,52 | 0,252 | -12,9 | 0,647 | 0,805 | 1 | 1 | 0,659 | 0,806 |
| SOLUSDT | 5m | MACD | 0,5 | 8.570 | 0,76 | -13,6 | -23,6 | -44,1 | 1,44 | -16,6 | 33,3 | -0,193 | -0,849 | 0,462 | -17,3 | 0,643 | 0,805 | 0,916 | 0,962 | 0,573 | 0,777 |
| BTCUSDT | 5m | RSI_MR | 0,487 | 687 | 1,19 | -0,686 | -1,76 | -3,68 | 1,76 | -0,617 | 1,39 | -0,00719 | -0,335 | 0,32 | -1,04 | 0,493 | 0,771 | 0,623 | 0,86 | 0,521 | 0,763 |
| ETHUSDT | 5m | RSI_MR | 0,497 | 707 | 0,204 | -1,41 | -2,33 | -3,99 | 0,898 | -0,976 | 2,12 | -0,167 | -0,553 | 0,219 | -1,23 | 0,663 | 0,805 | 0,595 | 0,86 | 0,677 | 0,806 |
| SOLUSDT | 5m | RSI_MR | 0,485 | 689 | 1,16 | 0,0359 | -0,795 | -2,73 | 1,44 | -0,561 | 1,48 | 0,127 | -0,514 | 0,769 | -1,25 | 0,439 | 0,771 | 0,573 | 0,86 | 0,427 | 0,763 |
| BTCUSDT | 15m | ADX_TREND | 0,21 | 1.054 | 1,85 | -2,08 | -4,31 | -8,14 | 1,77 | -1,11 | 2,31 | 0,289 | -0,0212 | 0,598 | -1,29 | 0,124 | 0,771 | 0,11 | 0,86 | 0,108 | 0,763 |
| ETHUSDT | 15m | ADX_TREND | 0,215 | 1.054 | 0,415 | -3,25 | -5,32 | -8,9 | 0,873 | -1,47 | 3,07 | 0,00733 | -0,337 | 0,352 | -1,57 | 0,467 | 0,771 | 0,311 | 0,86 | 0,479 | 0,763 |
| SOLUSDT | 15m | ADX_TREND | 0,209 | 1.014 | 0,653 | -1,76 | -3,52 | -7,5 | 1,39 | -1,71 | 3,83 | 0,0358 | -0,547 | 0,618 | -1,99 | 0,503 | 0,771 | 0,269 | 0,86 | 0,475 | 0,763 |
| BTCUSDT | 15m | BB_BREAKOUT | 0,267 | 1.368 | 1,24 | -3,44 | -6,08 | -10,6 | 1,77 | -1,71 | 3,53 | 0,113 | -0,207 | 0,432 | -1,94 | 0,307 | 0,771 | 0,0778 | 0,86 | 0,321 | 0,763 |
| ETHUSDT | 15m | BB_BREAKOUT | 0,267 | 1.341 | 1,03 | -3,25 | -5,67 | -9,86 | 0,873 | -1,7 | 3,5 | 0,175 | -0,179 | 0,53 | -1,84 | 0,285 | 0,771 | 0,244 | 0,86 | 0,269 | 0,763 |
| SOLUSDT | 15m | BB_BREAKOUT | 0,266 | 1.320 | -0,202 | -3,08 | -5,18 | -9,91 | 1,39 | -2,75 | 5,65 | -0,463 | -1,06 | 0,133 | -3,1 | 0,804 | 0,832 | 0,715 | 0,899 | 0,778 | 0,809 |
| BTCUSDT | 15m | BB_MR | 0,25 | 1.319 | 0,801 | -3,51 | -5,95 | -10,2 | 1,77 | -1,75 | 3,51 | 0,0168 | -0,29 | 0,324 | -1,96 | 0,523 | 0,771 | 0,952 | 0,98 | 0,463 | 0,763 |
| ETHUSDT | 15m | BB_MR | 0,268 | 1.397 | 0,464 | -3,36 | -5,52 | -9,31 | 0,873 | -1,93 | 3,96 | 0,0291 | -0,351 | 0,41 | -2,07 | 0,507 | 0,771 | 0,571 | 0,86 | 0,489 | 0,763 |
| SOLUSDT | 15m | BB_MR | 0,271 | 1.365 | 1,48 | -1,28 | -3,29 | -7,87 | 1,39 | -1,89 | 3,9 | 0,48 | -0,0991 | 1,06 | -2,25 | 0,184 | 0,771 | 0,565 | 0,86 | 0,206 | 0,763 |
| BTCUSDT | 15m | EMA_CROSS | 0,53 | 701 | 1,71 | -0,205 | -1,31 | -3,28 | 1,77 | -0,457 | 1,35 | 0,138 | -0,189 | 0,465 | -0,913 | 0,289 | 0,771 | 0,317 | 0,86 | 0,283 | 0,763 |
| ETHUSDT | 15m | EMA_CROSS | 0,513 | 732 | 1,02 | -0,804 | -1,85 | -3,72 | 0,873 | -0,71 | 1,55 | 0,136 | -0,252 | 0,525 | -0,961 | 0,331 | 0,771 | 0,565 | 0,86 | 0,343 | 0,763 |
| SOLUSDT | 15m | EMA_CROSS | 0,506 | 688 | 1,34 | 0,175 | -0,682 | -2,68 | 1,39 | -0,465 | 1,45 | 0,232 | -0,404 | 0,868 | -1,14 | 0,353 | 0,771 | 0,301 | 0,86 | 0,385 | 0,763 |
| BTCUSDT | 15m | EMA_TREND | 0,543 | 1.452 | 1,89 | -2,04 | -4,28 | -8,19 | 1,77 | -1,52 | 3,29 | 0,193 | -0,133 | 0,52 | -1,98 | 0,228 | 0,771 | 0,232 | 0,86 | 0,232 | 0,763 |
| ETHUSDT | 15m | EMA_TREND | 0,525 | 1.558 | 0,92 | -2,94 | -5,13 | -8,99 | 0,873 | -1,98 | 4,18 | 0,0945 | -0,293 | 0,482 | -2,24 | 0,341 | 0,771 | 0,659 | 0,875 | 0,381 | 0,763 |
| SOLUSDT | 15m | EMA_TREND | 0,521 | 1.468 | 1,45 | -0,976 | -2,75 | -6,83 | 1,39 | -1,93 | 4,32 | 0,31 | -0,332 | 0,951 | -2,63 | 0,299 | 0,771 | 0,255 | 0,86 | 0,325 | 0,763 |
| BTCUSDT | 15m | MACD | 0,503 | 2.832 | 1,16 | -6,77 | -11,2 | -18,6 | 1,77 | -3,86 | 7,83 | -0,0423 | -0,372 | 0,288 | -4,29 | 0,565 | 0,785 | 0,188 | 0,86 | 0,593 | 0,778 |
| ETHUSDT | 15m | MACD | 0,503 | 2.780 | 0,646 | -6,25 | -10,1 | -16,7 | 0,873 | -3,92 | 7,91 | -0,000588 | -0,392 | 0,391 | -4,17 | 0,477 | 0,771 | 0,519 | 0,86 | 0,461 | 0,763 |
| SOLUSDT | 15m | MACD | 0,501 | 2.848 | 0,493 | -4,47 | -8,08 | -16,1 | 1,39 | -5,37 | 11,1 | -0,347 | -0,981 | 0,286 | -6,04 | 0,695 | 0,813 | 0,79 | 0,902 | 0,689 | 0,806 |
| BTCUSDT | 15m | RSI_MR | 0,468 | 226 | 0,643 | 0,00629 | -0,362 | -1,03 | 1,77 | -0,122 | 0,542 | -0,186 | -0,511 | 0,138 | -0,525 | 0,741 | 0,827 | 0,433 | 0,86 | 0,745 | 0,806 |
| ETHUSDT | 15m | RSI_MR | 0,481 | 239 | 0,35 | -0,217 | -0,545 | -1,14 | 0,873 | -0,219 | 0,87 | -0,0954 | -0,485 | 0,295 | -0,455 | 0,633 | 0,805 | 0,22 | 0,86 | 0,623 | 0,797 |
| SOLUSDT | 15m | RSI_MR | 0,475 | 224 | 0,593 | 0,208 | -0,0762 | -0,743 | 1,39 | -0,051 | 0,854 | -0,24 | -0,873 | 0,392 | -0,688 | 0,655 | 0,805 | 0,762 | 0,899 | 0,657 | 0,806 |
| BTCUSDT | 1h | ADX_TREND | 0,243 | 292 | 1,13 | 0,036 | -0,591 | -1,71 | 1,51 | -0,151 | 0,467 | 0,111 | -0,21 | 0,433 | -0,326 | 0,325 | 0,771 | 0,433 | 0,86 | 0,285 | 0,763 |
| ETHUSDT | 1h | ADX_TREND | 0,223 | 293 | 0,603 | -0,421 | -1,01 | -2,07 | 0,664 | -0,276 | 0,682 | 0,081 | -0,254 | 0,416 | -0,358 | 0,381 | 0,771 | 0,725 | 0,899 | 0,403 | 0,763 |
| SOLUSDT | 1h | ADX_TREND | 0,24 | 302 | 0,321 | -0,417 | -0,962 | -2,23 | 1,15 | -0,453 | 0,895 | -0,103 | -0,638 | 0,431 | -0,708 | 0,613 | 0,804 | 0,285 | 0,86 | 0,545 | 0,763 |
| BTCUSDT | 1h | BB_BREAKOUT | 0,301 | 355 | 1,38 | 0,154 | -0,552 | -1,82 | 1,51 | -0,153 | 0,51 | 0,163 | -0,165 | 0,492 | -0,369 | 0,257 | 0,771 | 0,581 | 0,86 | 0,224 | 0,763 |
| ETHUSDT | 1h | BB_BREAKOUT | 0,282 | 340 | 0,427 | -0,639 | -1,25 | -2,35 | 0,664 | -0,381 | 0,891 | 0,0247 | -0,338 | 0,388 | -0,486 | 0,457 | 0,771 | 0,98 | 0,999 | 0,447 | 0,763 |
| SOLUSDT | 1h | BB_BREAKOUT | 0,29 | 322 | 0,703 | -0,0227 | -0,558 | -1,8 | 1,15 | -0,285 | 0,784 | 0,0519 | -0,52 | 0,624 | -0,592 | 0,463 | 0,771 | 0,255 | 0,86 | 0,457 | 0,763 |
| BTCUSDT | 1h | BB_MR | 0,269 | 336 | 0,428 | -0,785 | -1,48 | -2,73 | 1,51 | -0,392 | 0,895 | -0,0815 | -0,371 | 0,208 | -0,586 | 0,627 | 0,805 | 0,551 | 0,86 | 0,685 | 0,806 |
| ETHUSDT | 1h | BB_MR | 0,278 | 350 | 0,446 | -0,557 | -1,14 | -2,18 | 0,664 | -0,377 | 0,878 | 0,0442 | -0,333 | 0,422 | -0,48 | 0,449 | 0,771 | 0,17 | 0,86 | 0,441 | 0,763 |
| SOLUSDT | 1h | BB_MR | 0,278 | 333 | 0,884 | 0,121 | -0,441 | -1,75 | 1,15 | -0,222 | 0,751 | 0,15 | -0,379 | 0,68 | -0,516 | 0,357 | 0,771 | 0,331 | 0,86 | 0,417 | 0,763 |
| BTCUSDT | 1h | EMA_CROSS | 0,538 | 167 | 1,35 | 0,893 | 0,628 | 0,148 | 1,51 | 0,219 | 0,521 | 0,0819 | -0,258 | 0,422 | -0,169 | 0,383 | 0,771 | 0,756 | 0,899 | 0,305 | 0,763 |
| ETHUSDT | 1h | EMA_CROSS | 0,513 | 168 | 1,1 | 0,686 | 0,448 | 0,0154 | 0,664 | 0,174 | 0,333 | 0,235 | -0,163 | 0,632 | -0,0168 | 0,244 | 0,771 | 0,731 | 0,899 | 0,226 | 0,763 |
| SOLUSDT | 1h | EMA_CROSS | 0,519 | 152 | 1,64 | 1,38 | 1,19 | 0,735 | 1,15 | 0,798 | 0,474 | 0,552 | -0,0493 | 1,15 | 0,249 | 0,182 | 0,771 | 0,351 | 0,86 | 0,18 | 0,763 |
| BTCUSDT | 1h | EMA_TREND | 0,557 | 301 | 1,55 | 0,748 | 0,284 | -0,556 | 1,51 | 0,102 | 0,469 | 0,152 | -0,176 | 0,48 | -0,3 | 0,267 | 0,771 | 0,397 | 0,86 | 0,218 | 0,763 |
| ETHUSDT | 1h | EMA_TREND | 0,511 | 386 | 0,204 | -0,733 | -1,27 | -2,25 | 0,664 | -0,499 | 1,05 | -0,11 | -0,513 | 0,293 | -0,689 | 0,573 | 0,785 | 0,77 | 0,899 | 0,587 | 0,778 |
| SOLUSDT | 1h | EMA_TREND | 0,537 | 327 | 0,8 | 0,257 | -0,144 | -1,08 | 1,15 | -0,0996 | 1,12 | -0,014 | -0,639 | 0,611 | -0,667 | 0,467 | 0,771 | 0,527 | 0,86 | 0,461 | 0,763 |
| BTCUSDT | 1h | MACD | 0,492 | 667 | 1,1 | -0,762 | -1,83 | -3,75 | 1,51 | -0,626 | 1,32 | 0,0197 | -0,309 | 0,349 | -0,98 | 0,517 | 0,771 | 0,579 | 0,86 | 0,489 | 0,763 |
| ETHUSDT | 1h | MACD | 0,495 | 679 | 0,868 | -0,785 | -1,74 | -3,44 | 0,664 | -0,68 | 1,4 | 0,154 | -0,211 | 0,52 | -0,864 | 0,373 | 0,771 | 0,858 | 0,929 | 0,303 | 0,763 |
| SOLUSDT | 1h | MACD | 0,498 | 670 | 0,603 | -0,585 | -1,46 | -3,49 | 1,15 | -0,949 | 1,95 | -0,136 | -0,762 | 0,491 | -1,48 | 0,591 | 0,785 | 0,812 | 0,907 | 0,577 | 0,777 |
| BTCUSDT | 1h | RSI_MR | 0,44 | 66,2 | 0,279 | 0,0847 | -0,0275 | -0,231 | 1,51 | -0,00894 | 0,304 | -0,227 | -0,559 | 0,106 | -0,326 | 0,818 | 0,832 | 0,515 | 0,86 | 0,844 | 0,86 |
| ETHUSDT | 1h | RSI_MR | 0,447 | 70,9 | 0,228 | 0,0561 | -0,0434 | -0,224 | 0,664 | -0,017 | 0,537 | -0,0768 | -0,467 | 0,313 | -0,183 | 0,585 | 0,785 | 0,184 | 0,86 | 0,605 | 0,784 |
| SOLUSDT | 1h | RSI_MR | 0,449 | 58 | 0,0455 | -0,0646 | -0,146 | -0,337 | 1,15 | -0,0884 | 0,754 | -0,448 | -1,04 | 0,149 | -0,564 | 0,786 | 0,832 | 0,493 | 0,86 | 0,768 | 0,809 |
| BTCUSDT | 4h | ADX_TREND | 0,291 | 81,1 | 0,971 | 0,658 | 0,476 | 0,148 | 1,43 | 0,118 | 0,36 | 0,0473 | -0,255 | 0,35 | -0,0743 | 0,413 | 0,771 | 0,601 | 0,86 | 0,351 | 0,763 |
| ETHUSDT | 4h | ADX_TREND | 0,201 | 73 | 0,996 | 0,738 | 0,588 | 0,316 | 0,583 | 0,158 | 0,22 | 0,203 | -0,175 | 0,58 | 0,0931 | 0,214 | 0,771 | 0,513 | 0,86 | 0,281 | 0,763 |
| SOLUSDT | 4h | ADX_TREND | 0,276 | 76,4 | 1,39 | 1,22 | 1,09 | 0,781 | 1,43 | 0,546 | 0,553 | 0,346 | -0,259 | 0,951 | 0,193 | 0,265 | 0,771 | 0,427 | 0,86 | 0,295 | 0,763 |
| BTCUSDT | 4h | BB_BREAKOUT | 0,315 | 81,1 | 1,74 | 1,46 | 1,29 | 0,986 | 1,43 | 0,346 | 0,293 | 0,259 | -0,0718 | 0,591 | 0,138 | 0,162 | 0,771 | 0,601 | 0,86 | 0,11 | 0,763 |
| ETHUSDT | 4h | BB_BREAKOUT | 0,29 | 90,3 | 0,415 | 0,123 | -0,0459 | -0,353 | 0,583 | -0,0135 | 0,389 | 0,0285 | -0,311 | 0,368 | -0,107 | 0,437 | 0,771 | 0,764 | 0,899 | 0,479 | 0,763 |
| SOLUSDT | 4h | BB_BREAKOUT | 0,294 | 77,6 | 1,13 | 0,961 | 0,836 | 0,543 | 1,43 | 0,444 | 0,335 | 0,223 | -0,414 | 0,86 | 0,068 | 0,315 | 0,771 | 0,479 | 0,86 | 0,359 | 0,763 |
| BTCUSDT | 4h | BB_MR | 0,256 | 84,6 | 0,599 | 0,291 | 0,112 | -0,211 | 1,43 | 0,0293 | 0,26 | -0,0126 | -0,312 | 0,287 | -0,139 | 0,551 | 0,782 | 0,142 | 0,86 | 0,539 | 0,763 |
| ETHUSDT | 4h | BB_MR | 0,244 | 78,8 | -0,356 | -0,581 | -0,711 | -0,946 | 0,583 | -0,236 | 0,703 | -0,197 | -0,589 | 0,195 | -0,315 | 0,754 | 0,827 | 0,132 | 0,86 | 0,715 | 0,806 |
| SOLUSDT | 4h | BB_MR | 0,249 | 81,1 | 0,587 | 0,392 | 0,249 | -0,0889 | 1,43 | 0,119 | 0,413 | -0,0377 | -0,604 | 0,529 | -0,2 | 0,521 | 0,771 | 0,216 | 0,86 | 0,537 | 0,763 |
| BTCUSDT | 4h | EMA_CROSS | 0,579 | 40,5 | 1,27 | 1,16 | 1,09 | 0,969 | 1,43 | 0,367 | 0,38 | 0,0459 | -0,296 | 0,388 | -0,0149 | 0,427 | 0,771 | 0,647 | 0,873 | 0,359 | 0,763 |
| ETHUSDT | 4h | EMA_CROSS | 0,487 | 41,7 | 0,419 | 0,317 | 0,257 | 0,15 | 0,583 | 0,0997 | 0,466 | 0,00541 | -0,403 | 0,413 | -0,0571 | 0,457 | 0,771 | 0,784 | 0,902 | 0,457 | 0,763 |
| SOLUSDT | 4h | EMA_CROSS | 0,544 | 44 | 1,62 | 1,54 | 1,49 | 1,36 | 1,43 | 1,01 | 0,511 | 0,402 | -0,196 | 1 | 0,314 | 0,208 | 0,771 | 0,565 | 0,86 | 0,257 | 0,763 |
| BTCUSDT | 4h | EMA_TREND | 0,619 | 67,2 | 1,22 | 1,04 | 0,94 | 0,755 | 1,43 | 0,344 | 0,44 | 0,0359 | -0,307 | 0,379 | -0,0649 | 0,393 | 0,771 | 0,649 | 0,873 | 0,387 | 0,763 |
| ETHUSDT | 4h | EMA_TREND | 0,503 | 63,7 | 1,02 | 0,869 | 0,78 | 0,62 | 0,583 | 0,31 | 0,381 | 0,243 | -0,144 | 0,63 | 0,148 | 0,202 | 0,771 | 0,453 | 0,86 | 0,222 | 0,763 |
| SOLUSDT | 4h | EMA_TREND | 0,599 | 78,8 | 1,5 | 1,38 | 1,28 | 1,06 | 1,43 | 0,921 | 0,623 | 0,312 | -0,28 | 0,904 | 0,154 | 0,25 | 0,771 | 0,415 | 0,86 | 0,279 | 0,763 |
| BTCUSDT | 4h | MACD | 0,496 | 164 | 1,25 | 0,758 | 0,476 | -0,0353 | 1,43 | 0,153 | 0,454 | 0,0711 | -0,281 | 0,424 | -0,175 | 0,387 | 0,771 | 0,679 | 0,88 | 0,363 | 0,763 |
| ETHUSDT | 4h | MACD | 0,53 | 171 | 1,19 | 0,75 | 0,499 | 0,0413 | 0,583 | 0,186 | 0,402 | 0,272 | -0,126 | 0,669 | 0,0155 | 0,244 | 0,771 | 0,467 | 0,86 | 0,271 | 0,763 |
| SOLUSDT | 4h | MACD | 0,507 | 179 | 1,09 | 0,767 | 0,529 | -0,0288 | 1,43 | 0,339 | 0,798 | 0,0487 | -0,593 | 0,69 | -0,309 | 0,471 | 0,771 | 0,603 | 0,86 | 0,527 | 0,763 |
| BTCUSDT | 4h | RSI_MR | 0,424 | 22,6 | 1,28 | 1,22 | 1,18 | 1,1 | 1,43 | 0,366 | 0,285 | 0,119 | -0,213 | 0,452 | 0,0853 | 0,367 | 0,771 | 0,158 | 0,86 | 0,293 | 0,763 |
| ETHUSDT | 4h | RSI_MR | 0,494 | 19,1 | -0,0525 | -0,0979 | -0,124 | -0,172 | 0,583 | -0,0497 | 0,47 | -0,18 | -0,588 | 0,228 | -0,209 | 0,745 | 0,827 | 0,387 | 0,86 | 0,707 | 0,806 |
| SOLUSDT | 4h | RSI_MR | 0,428 | 15,6 | 0,179 | 0,145 | 0,12 | 0,0622 | 1,43 | 0,0647 | 0,521 | -0,452 | -1,07 | 0,164 | -0,483 | 0,802 | 0,832 | 0,615 | 0,86 | 0,743 | 0,806 |
| BTCUSDT | 1d | ADX_TREND | 0,318 | 5,66 | 2,21 | 2,19 | 2,18 | 2,17 | 2,25 | 0,681 | 0,0852 | 0,355 | -0,232 | 0,943 | 0,347 | 0,14 | 0,771 | 0,212 | 0,86 | 0,12 | 0,763 |
| ETHUSDT | 1d | ADX_TREND | 0,357 | 11,3 | 0,404 | 0,377 | 0,361 | 0,333 | 0,887 | 0,144 | 0,16 | -0,0373 | -1,02 | 0,949 | -0,0543 | 0,407 | 0,771 | 0,499 | 0,86 | 0,385 | 0,763 |
| SOLUSDT | 1d | ADX_TREND | 0,163 | 5,66 | 0,147 | 0,126 | 0,11 | 0,0735 | 0,889 | 0,0343 | 0,131 | -0,0567 | -0,554 | 0,44 | -0,068 | 0,385 | 0,771 | 0,549 | 0,86 | 0,425 | 0,763 |
| BTCUSDT | 1d | BB_BREAKOUT | 0,465 | 28,3 | -0,0254 | -0,104 | -0,15 | -0,233 | 2,25 | -0,0511 | 0,189 | -0,497 | -1,11 | 0,121 | -0,54 | 0,713 | 0,813 | 0,858 | 0,929 | 0,752 | 0,806 |
| ETHUSDT | 1d | BB_BREAKOUT | 0,364 | 17 | 0,676 | 0,636 | 0,612 | 0,57 | 0,887 | 0,246 | 0,185 | 0,0688 | -0,8 | 0,937 | 0,0433 | 0,333 | 0,771 | 0,483 | 0,86 | 0,339 | 0,763 |
| SOLUSDT | 1d | BB_BREAKOUT | 0,403 | 17 | 1,06 | 1,01 | 0,982 | 0,906 | 0,889 | 0,43 | 0,142 | 0,211 | -0,68 | 1,1 | 0,177 | 0,283 | 0,771 | 0,579 | 0,86 | 0,311 | 0,763 |
| BTCUSDT | 1d | BB_MR | 0,0543 | 5,66 | 3,25 | 3,2 | 3,17 | 3,11 | 2,25 | 0,315 | 0,00518 | 0,267 | -0,199 | 0,732 | 0,258 | 0,385 | 0,771 | 0,281 | 0,86 | 0,325 | 0,763 |
| ETHUSDT | 1d | BB_MR | 0,264 | 8,49 | -0,138 | -0,168 | -0,186 | -0,218 | 0,887 | -0,0498 | 0,132 | -0,184 | -0,664 | 0,297 | -0,196 | 0,711 | 0,813 | 0,673 | 0,88 | 0,794 | 0,818 |
| SOLUSDT | 1d | BB_MR | 0,256 | 8,49 | -0,35 | -0,377 | -0,397 | -0,444 | 0,889 | -0,145 | 0,23 | -0,289 | -1,16 | 0,579 | -0,306 | 0,756 | 0,827 | 0,615 | 0,86 | 0,705 | 0,806 |
| BTCUSDT | 1d | EMA_CROSS | 0,767 | 2,83 | 2,56 | 2,55 | 2,55 | 2,54 | 2,25 | 1,07 | 0,134 | 0,265 | -0,489 | 1,02 | 0,26 | 0,126 | 0,771 | 0,158 | 0,86 | 0,0998 | 0,763 |
| ETHUSDT | 1d | EMA_CROSS | 0,457 | 14,2 | 0,0224 | -0,00711 | -0,0242 | -0,0551 | 0,887 | -0,011 | 0,199 | -0,244 | -1,33 | 0,842 | -0,265 | 0,471 | 0,771 | 0,593 | 0,86 | 0,495 | 0,763 |
| SOLUSDT | 1d | EMA_CROSS | 0,659 | 11,3 | 0,645 | 0,623 | 0,607 | 0,569 | 0,889 | 0,362 | 0,353 | -0,0294 | -1,21 | 1,15 | -0,0521 | 0,315 | 0,771 | 0,481 | 0,86 | 0,367 | 0,763 |
| BTCUSDT | 1d | EMA_TREND | 0,853 | 14,2 | 2,17 | 2,14 | 2,12 | 2,08 | 2,25 | 0,922 | 0,134 | 0,0475 | -0,364 | 0,459 | 0,0263 | 0,134 | 0,771 | 0,134 | 0,86 | 0,0958 | 0,763 |
| ETHUSDT | 1d | EMA_TREND | 0,411 | 2,83 | 0,97 | 0,964 | 0,96 | 0,954 | 0,887 | 0,419 | 0,199 | 0,194 | -0,629 | 1,02 | 0,19 | 0,102 | 0,771 | 0,108 | 0,86 | 0,102 | 0,763 |
| SOLUSDT | 1d | EMA_TREND | 0,806 | 19,8 | 0,597 | 0,562 | 0,536 | 0,475 | 0,889 | 0,347 | 0,353 | -0,12 | -0,725 | 0,485 | -0,159 | 0,351 | 0,771 | 0,577 | 0,86 | 0,473 | 0,763 |
| BTCUSDT | 1d | MACD | 0,512 | 34 | 0,843 | 0,751 | 0,697 | 0,6 | 2,25 | 0,24 | 0,134 | -0,246 | -0,779 | 0,286 | -0,297 | 0,675 | 0,805 | 0,838 | 0,927 | 0,675 | 0,806 |
| ETHUSDT | 1d | MACD | 0,574 | 39,6 | -0,741 | -0,823 | -0,87 | -0,955 | 0,887 | -0,398 | 0,272 | -0,657 | -1,52 | 0,208 | -0,717 | 0,774 | 0,832 | 0,892 | 0,956 | 0,77 | 0,809 |
| SOLUSDT | 1d | MACD | 0,512 | 22,7 | 0,839 | 0,784 | 0,744 | 0,649 | 0,889 | 0,356 | 0,188 | 0,0796 | -0,762 | 0,921 | 0,0342 | 0,439 | 0,771 | 0,563 | 0,86 | 0,503 | 0,763 |
| BTCUSDT | 1d | RSI_MR | 0,45 | 5,66 | 0,788 | 0,768 | 0,757 | 0,736 | 2,25 | 0,204 | 0,174 | -0,26 | -1,08 | 0,562 | -0,268 | 0,914 | 0,914 | 0,912 | 0,962 | 0,944 | 0,944 |
| ETHUSDT | 1d | RSI_MR | 0,605 | 5,66 | 0,76 | 0,748 | 0,741 | 0,729 | 0,887 | 0,342 | 0,218 | 0,014 | -0,868 | 0,896 | 0,00555 | 0,519 | 0,771 | 0,475 | 0,86 | 0,495 | 0,763 |
| SOLUSDT | 1d | RSI_MR | 0 | 0 | 0 | 0 | 0 | 0 | 0,889 | 0 | 0 | 0 | – | – | 0 | 0,824 | 0,832 | 0,766 | 0,899 | 0,852 | 0,86 |


### Alle Regeln je Asset und Zeitebene — Holdout

| asset | timeframe | rule | exposure | turnover_per_year | sharpe_gross | sharpe_net_low | sharpe_net_base | sharpe_net_high | sharpe_buy_hold | ann_ret_net_base | max_dd_net_base | timing_alpha_ann | timing_alpha_ci_lo | timing_alpha_ci_hi | net_timing_alpha_base_ann | timing_alpha_ann_p_M1 | q_M1 | timing_alpha_ann_p_M2_L100 | q_M2_L100 | timing_alpha_ann_p_M3 | q_M3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTCUSDT | 5m | ADX_TREND | 0,207 | 3.169 | -0,41 | -14,1 | -21,1 | -31,4 | -0,56 | -4,84 | 9,26 | -0,0349 | -0,302 | 0,232 | -4,79 | 0,587 | 0,772 | 0,102 | 0,756 | 0,529 | 0,756 |
| ETHUSDT | 5m | ADX_TREND | 0,218 | 3.142 | 0,655 | -8,41 | -13,4 | -21,6 | -0,576 | -4,5 | 8,64 | 0,296 | -0,118 | 0,71 | -4,42 | 0,218 | 0,762 | 0,138 | 0,756 | 0,24 | 0,756 |
| SOLUSDT | 5m | ADX_TREND | 0,203 | 3.138 | -0,384 | -10,1 | -16,7 | -29,6 | -0,702 | -6,42 | 12,3 | -0,0301 | -0,496 | 0,436 | -6,31 | 0,525 | 0,762 | 0,407 | 0,858 | 0,513 | 0,756 |
| BTCUSDT | 5m | BB_BREAKOUT | 0,258 | 3.781 | -1,03 | -16 | -23,6 | -34,9 | -0,56 | -5,91 | 11,3 | -0,174 | -0,454 | 0,105 | -5,85 | 0,729 | 0,805 | 0,0978 | 0,756 | 0,713 | 0,805 |
| ETHUSDT | 5m | BB_BREAKOUT | 0,257 | 3.787 | -0,554 | -10,7 | -16,3 | -25,4 | -0,576 | -5,87 | 11,2 | -0,0946 | -0,525 | 0,335 | -5,77 | 0,593 | 0,772 | 0,902 | 0,946 | 0,641 | 0,756 |
| SOLUSDT | 5m | BB_BREAKOUT | 0,259 | 3.775 | -0,169 | -10,6 | -17,9 | -32 | -0,702 | -7,62 | 14,6 | 0,0728 | -0,412 | 0,557 | -7,48 | 0,479 | 0,762 | 0,986 | 0,996 | 0,489 | 0,756 |
| BTCUSDT | 5m | BB_MR | 0,259 | 3.921 | 0,461 | -13 | -20,1 | -31 | -0,56 | -5,76 | 11 | 0,191 | -0,105 | 0,487 | -5,69 | 0,279 | 0,762 | 0,94 | 0,968 | 0,265 | 0,756 |
| ETHUSDT | 5m | BB_MR | 0,261 | 3.984 | -0,148 | -9,45 | -14,6 | -23,2 | -0,576 | -6,04 | 11,5 | 0,0404 | -0,413 | 0,494 | -5,94 | 0,497 | 0,762 | 0,273 | 0,756 | 0,471 | 0,756 |
| SOLUSDT | 5m | BB_MR | 0,266 | 3.982 | 0,377 | -9,5 | -16,4 | -30,2 | -0,702 | -7,79 | 14,9 | 0,319 | -0,183 | 0,82 | -7,65 | 0,283 | 0,762 | 0,182 | 0,756 | 0,339 | 0,756 |
| BTCUSDT | 5m | EMA_CROSS | 0,506 | 2.163 | -0,325 | -7,13 | -10,9 | -17,2 | -0,56 | -3,34 | 6,41 | 0,0313 | -0,279 | 0,342 | -3,21 | 0,455 | 0,762 | 0,15 | 0,756 | 0,495 | 0,756 |
| ETHUSDT | 5m | EMA_CROSS | 0,511 | 2.143 | 0,399 | -4,19 | -6,79 | -11,3 | -0,576 | -3,04 | 5,87 | 0,372 | -0,0974 | 0,842 | -2,84 | 0,188 | 0,762 | 0,182 | 0,756 | 0,246 | 0,756 |
| SOLUSDT | 5m | EMA_CROSS | 0,499 | 2.134 | -0,242 | -4,96 | -8,36 | -15,8 | -0,702 | -4,39 | 8,45 | 0,148 | -0,382 | 0,679 | -4,12 | 0,387 | 0,762 | 0,499 | 0,897 | 0,423 | 0,756 |
| BTCUSDT | 5m | EMA_TREND | 0,504 | 4.366 | -0,0405 | -13,9 | -21,2 | -32,6 | -0,56 | -6,56 | 12,5 | 0,116 | -0,194 | 0,426 | -6,43 | 0,371 | 0,762 | 0,024 | 0,756 | 0,363 | 0,756 |
| ETHUSDT | 5m | EMA_TREND | 0,504 | 4.326 | 0,568 | -8,86 | -14,1 | -22,9 | -0,576 | -6,24 | 12 | 0,439 | -0,0279 | 0,905 | -6,05 | 0,148 | 0,762 | 0,172 | 0,756 | 0,208 | 0,756 |
| SOLUSDT | 5m | EMA_TREND | 0,489 | 4.228 | 0,469 | -8,92 | -15,5 | -29,1 | -0,702 | -8,22 | 15,8 | 0,509 | -0,0285 | 1,05 | -7,95 | 0,212 | 0,762 | 0,261 | 0,756 | 0,281 | 0,756 |
| BTCUSDT | 5m | MACD | 0,496 | 8.480 | -1,05 | -25,9 | -38,5 | -56,3 | -0,56 | -13 | 24,9 | -0,201 | -0,511 | 0,109 | -12,9 | 0,747 | 0,816 | 0,858 | 0,946 | 0,758 | 0,83 |
| ETHUSDT | 5m | MACD | 0,498 | 8.477 | -0,556 | -17,7 | -27 | -41,9 | -0,576 | -13 | 24,8 | -0,0662 | -0,535 | 0,402 | -12,8 | 0,547 | 0,762 | 1 | 1 | 0,609 | 0,756 |
| SOLUSDT | 5m | MACD | 0,502 | 8.455 | -0,745 | -18,4 | -30,4 | -52,9 | -0,702 | -17,3 | 33,1 | -0,129 | -0,663 | 0,406 | -17 | 0,597 | 0,772 | 0,91 | 0,946 | 0,555 | 0,756 |
| BTCUSDT | 5m | RSI_MR | 0,512 | 721 | -0,678 | -2,67 | -3,81 | -5,84 | -0,56 | -1,31 | 2,59 | -0,102 | -0,414 | 0,21 | -1,18 | 0,613 | 0,772 | 0,76 | 0,946 | 0,623 | 0,756 |
| ETHUSDT | 5m | RSI_MR | 0,495 | 697 | -1,51 | -2,84 | -3,6 | -4,97 | -0,576 | -1,8 | 3,55 | -0,56 | -1,03 | -0,0893 | -1,61 | 0,914 | 0,923 | 0,91 | 0,946 | 0,88 | 0,901 |
| SOLUSDT | 5m | RSI_MR | 0,514 | 705 | -0,959 | -2,34 | -3,36 | -5,69 | -0,702 | -1,97 | 3,88 | -0,278 | -0,81 | 0,253 | -1,69 | 0,673 | 0,778 | 0,79 | 0,946 | 0,625 | 0,756 |
| BTCUSDT | 15m | ADX_TREND | 0,208 | 1.095 | -0,685 | -5,61 | -8,33 | -12,8 | -0,628 | -1,79 | 3,4 | -0,0843 | -0,344 | 0,175 | -1,73 | 0,609 | 0,772 | 0,653 | 0,946 | 0,605 | 0,756 |
| ETHUSDT | 15m | ADX_TREND | 0,224 | 1.131 | 0,28 | -3,11 | -5,04 | -8,4 | -0,629 | -1,61 | 3,06 | 0,181 | -0,22 | 0,583 | -1,52 | 0,273 | 0,762 | 0,156 | 0,756 | 0,291 | 0,756 |
| SOLUSDT | 15m | ADX_TREND | 0,21 | 1.063 | 0,0365 | -3,37 | -5,83 | -11,2 | -0,741 | -2,11 | 4,08 | 0,133 | -0,296 | 0,563 | -1,99 | 0,381 | 0,762 | 0,234 | 0,756 | 0,391 | 0,756 |
| BTCUSDT | 15m | BB_BREAKOUT | 0,259 | 1.288 | -0,699 | -5,92 | -8,82 | -13,7 | -0,628 | -2,09 | 3,99 | -0,0891 | -0,363 | 0,184 | -2,02 | 0,629 | 0,772 | 0,269 | 0,756 | 0,641 | 0,756 |
| ETHUSDT | 15m | BB_BREAKOUT | 0,266 | 1.289 | 0,411 | -3,15 | -5,18 | -8,72 | -0,629 | -1,79 | 3,46 | 0,251 | -0,168 | 0,67 | -1,68 | 0,248 | 0,762 | 0,18 | 0,756 | 0,275 | 0,756 |
| SOLUSDT | 15m | BB_BREAKOUT | 0,258 | 1.271 | -0,348 | -4 | -6,63 | -12,4 | -0,741 | -2,68 | 5,2 | 0,00928 | -0,465 | 0,483 | -2,53 | 0,515 | 0,762 | 0,357 | 0,816 | 0,513 | 0,756 |
| BTCUSDT | 15m | BB_MR | 0,263 | 1.362 | 0,228 | -4,58 | -7,27 | -11,9 | -0,628 | -1,98 | 3,77 | 0,135 | -0,159 | 0,429 | -1,91 | 0,339 | 0,762 | 0,892 | 0,946 | 0,333 | 0,756 |
| ETHUSDT | 15m | BB_MR | 0,267 | 1.354 | -0,958 | -4,15 | -5,97 | -9,18 | -0,629 | -2,42 | 4,6 | -0,273 | -0,742 | 0,195 | -2,3 | 0,812 | 0,862 | 0,864 | 0,946 | 0,743 | 0,821 |
| SOLUSDT | 15m | BB_MR | 0,278 | 1.379 | -0,299 | -3,72 | -6,19 | -11,7 | -0,741 | -2,9 | 5,51 | 0,0217 | -0,492 | 0,535 | -2,74 | 0,491 | 0,762 | 0,864 | 0,946 | 0,489 | 0,756 |
| BTCUSDT | 15m | EMA_CROSS | 0,506 | 690 | -0,172 | -2,38 | -3,63 | -5,85 | -0,628 | -1,09 | 2,09 | 0,0909 | -0,216 | 0,398 | -0,944 | 0,385 | 0,762 | 0,353 | 0,816 | 0,371 | 0,756 |
| ETHUSDT | 15m | EMA_CROSS | 0,504 | 711 | 0,284 | -1,28 | -2,18 | -3,79 | -0,629 | -0,944 | 1,8 | 0,332 | -0,132 | 0,796 | -0,735 | 0,212 | 0,762 | 0,375 | 0,821 | 0,198 | 0,756 |
| SOLUSDT | 15m | EMA_CROSS | 0,488 | 671 | 0,18 | -1,33 | -2,45 | -5 | -0,741 | -1,25 | 2,72 | 0,371 | -0,144 | 0,887 | -0,971 | 0,263 | 0,762 | 0,206 | 0,756 | 0,295 | 0,756 |
| BTCUSDT | 15m | EMA_TREND | 0,488 | 1.407 | -0,542 | -5,15 | -7,75 | -12,2 | -0,628 | -2,27 | 4,33 | -0,019 | -0,325 | 0,287 | -2,13 | 0,511 | 0,762 | 0,511 | 0,897 | 0,533 | 0,756 |
| ETHUSDT | 15m | EMA_TREND | 0,479 | 1.446 | 0,155 | -3,11 | -4,97 | -8,26 | -0,629 | -2,1 | 4 | 0,264 | -0,196 | 0,724 | -1,91 | 0,222 | 0,762 | 0,463 | 0,883 | 0,273 | 0,756 |
| SOLUSDT | 15m | EMA_TREND | 0,467 | 1.363 | 0,189 | -2,94 | -5,21 | -10,3 | -0,741 | -2,63 | 5,42 | 0,363 | -0,15 | 0,875 | -2,36 | 0,287 | 0,762 | 0,24 | 0,756 | 0,303 | 0,756 |
| BTCUSDT | 15m | MACD | 0,501 | 2.759 | -0,667 | -9,01 | -13,6 | -21,2 | -0,628 | -4,35 | 8,26 | -0,0665 | -0,379 | 0,246 | -4,21 | 0,555 | 0,762 | 0,214 | 0,756 | 0,579 | 0,756 |
| ETHUSDT | 15m | MACD | 0,502 | 2.762 | -0,222 | -5,91 | -9,12 | -14,7 | -0,629 | -4,25 | 8,07 | 0,107 | -0,372 | 0,586 | -4,04 | 0,375 | 0,762 | 0,411 | 0,858 | 0,441 | 0,756 |
| SOLUSDT | 15m | MACD | 0,503 | 2.777 | -0,92 | -6,79 | -11 | -20,1 | -0,741 | -6,05 | 11,5 | -0,208 | -0,749 | 0,332 | -5,76 | 0,635 | 0,772 | 0,713 | 0,946 | 0,615 | 0,756 |
| BTCUSDT | 15m | RSI_MR | 0,505 | 243 | -0,134 | -0,814 | -1,21 | -1,91 | -0,628 | -0,41 | 0,892 | 0,0961 | -0,21 | 0,403 | -0,269 | 0,405 | 0,762 | 0,164 | 0,756 | 0,391 | 0,756 |
| ETHUSDT | 15m | RSI_MR | 0,512 | 255 | -0,178 | -0,662 | -0,941 | -1,45 | -0,629 | -0,472 | 1,06 | 0,124 | -0,346 | 0,594 | -0,259 | 0,369 | 0,762 | 0,0858 | 0,756 | 0,403 | 0,756 |
| SOLUSDT | 15m | RSI_MR | 0,507 | 245 | -0,302 | -0,788 | -1,15 | -1,98 | -0,741 | -0,664 | 1,36 | 0,116 | -0,406 | 0,639 | -0,373 | 0,417 | 0,762 | 0,521 | 0,897 | 0,433 | 0,756 |
| BTCUSDT | 1h | ADX_TREND | 0,212 | 295 | -0,78 | -2,16 | -2,94 | -4,33 | -0,704 | -0,6 | 1,13 | -0,0926 | -0,345 | 0,16 | -0,535 | 0,647 | 0,772 | 0,774 | 0,946 | 0,691 | 0,795 |
| ETHUSDT | 1h | ADX_TREND | 0,216 | 281 | 0,289 | -0,597 | -1,11 | -2,03 | -0,573 | -0,334 | 0,637 | 0,168 | -0,251 | 0,587 | -0,253 | 0,293 | 0,762 | 0,573 | 0,946 | 0,297 | 0,756 |
| SOLUSDT | 1h | ADX_TREND | 0,209 | 276 | -0,32 | -1,29 | -2 | -3,63 | -0,93 | -0,658 | 1,23 | 0,0388 | -0,387 | 0,464 | -0,514 | 0,477 | 0,762 | 0,208 | 0,756 | 0,473 | 0,756 |
| BTCUSDT | 1h | BB_BREAKOUT | 0,26 | 312 | -0,0822 | -1,42 | -2,19 | -3,56 | -0,704 | -0,486 | 0,963 | 0,0617 | -0,21 | 0,333 | -0,407 | 0,387 | 0,762 | 0,786 | 0,946 | 0,365 | 0,756 |
| ETHUSDT | 1h | BB_BREAKOUT | 0,269 | 324 | 0,368 | -0,582 | -1,13 | -2,12 | -0,573 | -0,367 | 0,884 | 0,22 | -0,197 | 0,638 | -0,266 | 0,273 | 0,762 | 0,864 | 0,946 | 0,273 | 0,756 |
| SOLUSDT | 1h | BB_BREAKOUT | 0,255 | 306 | 0,0218 | -0,921 | -1,61 | -3,21 | -0,93 | -0,603 | 1,29 | 0,184 | -0,264 | 0,632 | -0,428 | 0,343 | 0,762 | 0,194 | 0,756 | 0,407 | 0,756 |
| BTCUSDT | 1h | BB_MR | 0,289 | 337 | -0,901 | -2,08 | -2,75 | -3,95 | -0,704 | -0,749 | 1,45 | -0,156 | -0,44 | 0,129 | -0,661 | 0,715 | 0,798 | 0,635 | 0,946 | 0,802 | 0,851 |
| ETHUSDT | 1h | BB_MR | 0,274 | 334 | -0,543 | -1,34 | -1,79 | -2,62 | -0,573 | -0,718 | 1,44 | -0,114 | -0,565 | 0,337 | -0,615 | 0,675 | 0,778 | 0,335 | 0,816 | 0,615 | 0,756 |
| SOLUSDT | 1h | BB_MR | 0,297 | 343 | -0,675 | -1,57 | -2,23 | -3,75 | -0,93 | -0,981 | 1,85 | -0,0914 | -0,571 | 0,389 | -0,776 | 0,575 | 0,772 | 0,499 | 0,897 | 0,579 | 0,756 |
| BTCUSDT | 1h | EMA_CROSS | 0,484 | 169 | -0,527 | -1,09 | -1,42 | -2,01 | -0,704 | -0,403 | 0,751 | -0,000361 | -0,313 | 0,313 | -0,254 | 0,481 | 0,762 | 0,872 | 0,946 | 0,489 | 0,756 |
| ETHUSDT | 1h | EMA_CROSS | 0,479 | 186 | -0,794 | -1,22 | -1,46 | -1,91 | -0,573 | -0,61 | 1,17 | -0,151 | -0,648 | 0,346 | -0,43 | 0,657 | 0,775 | 0,952 | 0,971 | 0,629 | 0,756 |
| SOLUSDT | 1h | EMA_CROSS | 0,461 | 167 | -0,575 | -0,984 | -1,29 | -1,99 | -0,93 | -0,603 | 1,15 | 0,0475 | -0,482 | 0,577 | -0,286 | 0,433 | 0,762 | 0,76 | 0,946 | 0,451 | 0,756 |
| BTCUSDT | 1h | EMA_TREND | 0,472 | 343 | -0,764 | -1,98 | -2,67 | -3,91 | -0,704 | -0,718 | 1,33 | -0,0595 | -0,368 | 0,249 | -0,573 | 0,533 | 0,762 | 0,717 | 0,946 | 0,577 | 0,756 |
| ETHUSDT | 1h | EMA_TREND | 0,453 | 338 | 0,0324 | -0,775 | -1,24 | -2,08 | -0,573 | -0,494 | 1,27 | 0,183 | -0,289 | 0,655 | -0,324 | 0,309 | 0,762 | 0,471 | 0,883 | 0,283 | 0,756 |
| SOLUSDT | 1h | EMA_TREND | 0,438 | 368 | -0,601 | -1,55 | -2,25 | -3,86 | -0,93 | -1 | 1,87 | 0,0341 | -0,462 | 0,53 | -0,702 | 0,449 | 0,762 | 0,513 | 0,897 | 0,447 | 0,756 |
| BTCUSDT | 1h | MACD | 0,506 | 668 | -0,0453 | -2,18 | -3,4 | -5,56 | -0,704 | -1,02 | 1,91 | 0,142 | -0,167 | 0,451 | -0,86 | 0,339 | 0,762 | 0,425 | 0,858 | 0,279 | 0,756 |
| ETHUSDT | 1h | MACD | 0,511 | 657 | -0,0536 | -1,47 | -2,28 | -3,75 | -0,573 | -1,01 | 2,05 | 0,168 | -0,302 | 0,638 | -0,817 | 0,337 | 0,762 | 0,846 | 0,946 | 0,343 | 0,756 |
| SOLUSDT | 1h | MACD | 0,504 | 666 | -0,23 | -1,7 | -2,79 | -5,28 | -0,93 | -1,45 | 2,71 | 0,228 | -0,283 | 0,738 | -1,1 | 0,343 | 0,762 | 0,619 | 0,946 | 0,397 | 0,756 |
| BTCUSDT | 1h | RSI_MR | 0,537 | 71 | -0,233 | -0,432 | -0,548 | -0,757 | -0,704 | -0,185 | 0,722 | 0,0864 | -0,229 | 0,402 | -0,0201 | 0,429 | 0,762 | 0,138 | 0,756 | 0,371 | 0,756 |
| ETHUSDT | 1h | RSI_MR | 0,511 | 73,2 | -0,754 | -0,893 | -0,973 | -1,12 | -0,573 | -0,488 | 1,05 | -0,186 | -0,672 | 0,299 | -0,296 | 0,683 | 0,779 | 0,325 | 0,816 | 0,723 | 0,807 |
| SOLUSDT | 1h | RSI_MR | 0,513 | 67,2 | -0,419 | -0,556 | -0,656 | -0,893 | -0,93 | -0,371 | 0,98 | 0,116 | -0,408 | 0,641 | -0,0183 | 0,451 | 0,762 | 0,18 | 0,756 | 0,439 | 0,756 |
| BTCUSDT | 4h | ADX_TREND | 0,209 | 75,7 | 0,476 | 0,0461 | -0,202 | -0,651 | -0,503 | -0,0339 | 0,249 | 0,122 | -0,126 | 0,369 | 0,00818 | 0,279 | 0,762 | 0,455 | 0,883 | 0,216 | 0,756 |
| ETHUSDT | 4h | ADX_TREND | 0,219 | 75,7 | 0,00105 | -0,255 | -0,403 | -0,671 | 0,0497 | -0,113 | 0,711 | -0,00633 | -0,404 | 0,391 | -0,12 | 0,451 | 0,762 | 0,705 | 0,946 | 0,523 | 0,756 |
| SOLUSDT | 4h | ADX_TREND | 0,228 | 85,4 | -0,57 | -0,875 | -1,1 | -1,62 | -0,455 | -0,354 | 0,591 | -0,114 | -0,518 | 0,289 | -0,285 | 0,551 | 0,762 | 0,786 | 0,946 | 0,541 | 0,756 |
| BTCUSDT | 4h | BB_BREAKOUT | 0,279 | 81,8 | -0,0641 | -0,45 | -0,673 | -1,07 | -0,503 | -0,135 | 0,432 | 0,0433 | -0,259 | 0,345 | -0,0793 | 0,429 | 0,762 | 0,862 | 0,946 | 0,401 | 0,756 |
| ETHUSDT | 4h | BB_BREAKOUT | 0,276 | 86,6 | 0,376 | 0,119 | -0,0292 | -0,299 | 0,0497 | -0,00937 | 0,722 | 0,112 | -0,378 | 0,603 | -0,0177 | 0,365 | 0,762 | 0,743 | 0,946 | 0,417 | 0,756 |
| SOLUSDT | 4h | BB_BREAKOUT | 0,257 | 84,2 | -0,457 | -0,743 | -0,952 | -1,44 | -0,455 | -0,323 | 0,895 | -0,0766 | -0,553 | 0,4 | -0,245 | 0,515 | 0,762 | 0,711 | 0,946 | 0,529 | 0,756 |
| BTCUSDT | 4h | BB_MR | 0,275 | 79,3 | -0,514 | -0,831 | -1,01 | -1,35 | -0,503 | -0,241 | 0,546 | -0,0665 | -0,372 | 0,239 | -0,185 | 0,635 | 0,772 | 0,214 | 0,756 | 0,675 | 0,787 |
| ETHUSDT | 4h | BB_MR | 0,269 | 78,1 | 0,0627 | -0,157 | -0,284 | -0,514 | 0,0497 | -0,0959 | 0,569 | 0,0131 | -0,444 | 0,47 | -0,104 | 0,541 | 0,762 | 0,0519 | 0,756 | 0,541 | 0,756 |
| SOLUSDT | 4h | BB_MR | 0,287 | 84,2 | 0,345 | 0,0862 | -0,105 | -0,552 | -0,455 | -0,0392 | 0,542 | 0,216 | -0,297 | 0,728 | 0,0475 | 0,339 | 0,762 | 0,0838 | 0,756 | 0,411 | 0,756 |
| BTCUSDT | 4h | EMA_CROSS | 0,488 | 39 | 0,557 | 0,409 | 0,324 | 0,168 | -0,503 | 0,0814 | 0,358 | 0,238 | -0,0771 | 0,554 | 0,18 | 0,166 | 0,762 | 0,353 | 0,816 | 0,142 | 0,756 |
| ETHUSDT | 4h | EMA_CROSS | 0,489 | 40,3 | 0,469 | 0,373 | 0,318 | 0,217 | 0,0497 | 0,127 | 0,728 | 0,173 | -0,339 | 0,685 | 0,112 | 0,309 | 0,762 | 0,623 | 0,946 | 0,305 | 0,756 |
| SOLUSDT | 4h | EMA_CROSS | 0,478 | 37,8 | 0,405 | 0,304 | 0,229 | 0,0533 | -0,455 | 0,0987 | 0,723 | 0,319 | -0,181 | 0,819 | 0,243 | 0,236 | 0,762 | 0,635 | 0,946 | 0,301 | 0,756 |
| BTCUSDT | 4h | EMA_TREND | 0,49 | 75,7 | 0,472 | 0,163 | -0,0162 | -0,34 | -0,503 | -0,00377 | 0,388 | 0,208 | -0,102 | 0,519 | 0,0949 | 0,182 | 0,762 | 0,351 | 0,816 | 0,146 | 0,756 |
| ETHUSDT | 4h | EMA_TREND | 0,522 | 61 | 1,13 | 0,99 | 0,908 | 0,758 | 0,0497 | 0,37 | 0,482 | 0,446 | -0,0378 | 0,93 | 0,354 | 0,0898 | 0,762 | 0,253 | 0,756 | 0,144 | 0,756 |
| SOLUSDT | 4h | EMA_TREND | 0,434 | 76,9 | 0,342 | 0,125 | -0,035 | -0,409 | -0,455 | -0,0143 | 0,793 | 0,271 | -0,215 | 0,756 | 0,117 | 0,246 | 0,762 | 0,437 | 0,866 | 0,259 | 0,756 |
| BTCUSDT | 4h | MACD | 0,506 | 166 | -0,212 | -0,77 | -1,09 | -1,67 | -0,503 | -0,309 | 0,706 | 0,042 | -0,26 | 0,344 | -0,207 | 0,449 | 0,762 | 0,705 | 0,946 | 0,433 | 0,756 |
| ETHUSDT | 4h | MACD | 0,508 | 163 | 0,334 | -0,0254 | -0,233 | -0,611 | 0,0497 | -0,101 | 1,11 | 0,128 | -0,37 | 0,627 | -0,116 | 0,369 | 0,762 | 0,637 | 0,946 | 0,403 | 0,756 |
| SOLUSDT | 4h | MACD | 0,503 | 171 | -0,249 | -0,674 | -0,988 | -1,72 | -0,455 | -0,456 | 1,28 | 0,0372 | -0,475 | 0,55 | -0,304 | 0,491 | 0,762 | 0,543 | 0,919 | 0,485 | 0,756 |
| BTCUSDT | 4h | RSI_MR | 0,487 | 16,5 | -0,898 | -0,948 | -0,976 | -1,03 | -0,503 | -0,306 | 0,787 | -0,183 | -0,503 | 0,136 | -0,208 | 0,796 | 0,862 | 0,583 | 0,946 | 0,788 | 0,845 |
| ETHUSDT | 4h | RSI_MR | 0,393 | 16,5 | -0,47 | -0,509 | -0,531 | -0,571 | 0,0497 | -0,217 | 0,977 | -0,204 | -0,701 | 0,294 | -0,228 | 0,703 | 0,793 | 0,417 | 0,858 | 0,697 | 0,795 |
| SOLUSDT | 4h | RSI_MR | 0,469 | 16,5 | -0,528 | -0,567 | -0,596 | -0,663 | -0,455 | -0,291 | 0,97 | -0,116 | -0,638 | 0,407 | -0,149 | 0,647 | 0,772 | 0,373 | 0,821 | 0,601 | 0,756 |
| BTCUSDT | 1d | ADX_TREND | 0,515 | 7,53 | 0,748 | 0,72 | 0,704 | 0,675 | -2,67 | 0,183 | 0,0717 | 0,727 | 0,187 | 1,27 | 0,716 | 0,0459 | 0,762 | 0,0519 | 0,756 | 0,0499 | 0,749 |
| ETHUSDT | 1d | ADX_TREND | 0,485 | 15,1 | -0,953 | -0,994 | -1,02 | -1,06 | -3,11 | -0,334 | 0,199 | 0,427 | -0,382 | 1,24 | 0,404 | 0,128 | 0,762 | 0,226 | 0,756 | 0,136 | 0,756 |
| SOLUSDT | 1d | ADX_TREND | 0,474 | 15,1 | 0,428 | 0,389 | 0,359 | 0,291 | -2,08 | 0,16 | 0,166 | 0,774 | -0,311 | 1,86 | 0,744 | 0,0978 | 0,762 | 0,148 | 0,756 | 0,0978 | 0,756 |
| BTCUSDT | 1d | BB_BREAKOUT | 0,33 | 15,1 | -1,11 | -1,19 | -1,24 | -1,33 | -2,67 | -0,202 | 0,0805 | 0,162 | -0,394 | 0,719 | 0,14 | 0,269 | 0,762 | 0,313 | 0,816 | 0,204 | 0,756 |
| ETHUSDT | 1d | BB_BREAKOUT | 0,371 | 15,1 | -0,573 | -0,64 | -0,678 | -0,748 | -3,11 | -0,145 | 0,0771 | 0,443 | -0,0164 | 0,902 | 0,42 | 0,17 | 0,762 | 0,236 | 0,756 | 0,188 | 0,756 |
| SOLUSDT | 1d | BB_BREAKOUT | 0,371 | 15,1 | 0,326 | 0,272 | 0,233 | 0,14 | -2,08 | 0,0758 | 0,12 | 0,563 | -0,0901 | 1,22 | 0,532 | 0,212 | 0,762 | 0,343 | 0,816 | 0,182 | 0,756 |
| BTCUSDT | 1d | BB_MR | 0,237 | 11,3 | -2,37 | -2,41 | -2,43 | -2,47 | -2,67 | -0,555 | 0,195 | -0,293 | -0,861 | 0,275 | -0,31 | 0,812 | 0,862 | 0,808 | 0,946 | 0,884 | 0,901 |
| ETHUSDT | 1d | BB_MR | 0,505 | 11,3 | -3,22 | -3,24 | -3,26 | -3,29 | -3,11 | -1,19 | 0,335 | -0,399 | -1,2 | 0,399 | -0,415 | 0,846 | 0,88 | 0,8 | 0,946 | 0,818 | 0,859 |
| SOLUSDT | 1d | BB_MR | 0,567 | 11,3 | -2,29 | -2,32 | -2,34 | -2,39 | -2,08 | -1,07 | 0,48 | -0,347 | -1,18 | 0,489 | -0,37 | 0,828 | 0,87 | 0,709 | 0,946 | 0,766 | 0,83 |
| BTCUSDT | 1d | EMA_CROSS | 0,722 | 7,53 | -0,363 | -0,388 | -0,402 | -0,428 | -2,67 | -0,117 | 0,122 | 0,641 | -0,0786 | 1,36 | 0,63 | 0,0319 | 0,762 | 0,0439 | 0,756 | 0,0299 | 0,749 |
| ETHUSDT | 1d | EMA_CROSS | 0,629 | 7,53 | -0,604 | -0,626 | -0,638 | -0,662 | -3,11 | -0,203 | 0,164 | 0,766 | 0,0256 | 1,51 | 0,755 | 0,0379 | 0,762 | 0,0699 | 0,756 | 0,0459 | 0,749 |
| SOLUSDT | 1d | EMA_CROSS | 0,66 | 7,53 | 0,195 | 0,176 | 0,162 | 0,128 | -2,08 | 0,0737 | 0,191 | 0,901 | -0,015 | 1,82 | 0,885 | 0,0499 | 0,762 | 0,12 | 0,756 | 0,0399 | 0,749 |
| BTCUSDT | 1d | EMA_TREND | 0,753 | 7,53 | -0,442 | -0,464 | -0,477 | -0,501 | -2,67 | -0,152 | 0,131 | 0,638 | -0,0798 | 1,36 | 0,626 | 0,014 | 0,762 | 0,022 | 0,756 | 0,016 | 0,749 |
| ETHUSDT | 1d | EMA_TREND | 0,691 | 15,1 | -1,82 | -1,86 | -1,88 | -1,91 | -3,11 | -0,689 | 0,293 | 0,386 | -0,413 | 1,19 | 0,364 | 0,0559 | 0,762 | 0,0659 | 0,756 | 0,0479 | 0,749 |
| SOLUSDT | 1d | EMA_TREND | 0,68 | 7,53 | -0,271 | -0,289 | -0,303 | -0,334 | -2,08 | -0,144 | 0,247 | 0,708 | -0,166 | 1,58 | 0,693 | 0,024 | 0,762 | 0,106 | 0,756 | 0,0399 | 0,749 |
| BTCUSDT | 1d | MACD | 0,206 | 26,4 | -2,71 | -2,91 | -3,03 | -3,23 | -2,67 | -0,32 | 0,11 | -0,0667 | -0,529 | 0,395 | -0,106 | 0,543 | 0,762 | 0,687 | 0,946 | 0,481 | 0,756 |
| ETHUSDT | 1d | MACD | 0,237 | 26,4 | -2,54 | -2,63 | -2,69 | -2,78 | -3,11 | -0,644 | 0,194 | -0,243 | -0,824 | 0,338 | -0,283 | 0,559 | 0,762 | 0,679 | 0,946 | 0,605 | 0,756 |
| SOLUSDT | 1d | MACD | 0,299 | 18,8 | 1,05 | 0,972 | 0,918 | 0,79 | -2,08 | 0,281 | 0,0875 | 0,687 | 0,226 | 1,15 | 0,649 | 0,295 | 0,762 | 0,257 | 0,756 | 0,329 | 0,756 |
| BTCUSDT | 1d | RSI_MR | 0 | 0 | 0 | 0 | 0 | 0 | -2,67 | 0 | 0 | 0 | – | – | 0 | 0,858 | 0,883 | 0,856 | 0,946 | 0,892 | 0,901 |
| ETHUSDT | 1d | RSI_MR | 0 | 0 | 0 | 0 | 0 | 0 | -3,11 | 0 | 0 | 0 | – | – | 0 | 0,866 | 0,883 | 0,776 | 0,946 | 0,872 | 0,901 |
| SOLUSDT | 1d | RSI_MR | 0,309 | 3,77 | -3,21 | -3,23 | -3,23 | -3,25 | -2,08 | -1,14 | 0,338 | -0,75 | -1,63 | 0,135 | -0,757 | 0,972 | 0,972 | 0,892 | 0,946 | 0,966 | 0,966 |


## 9. Experiment F — nullmodellbereinigte Indikatoren

### Häufigkeit und Persistenz ungewöhnlicher Zustände vs. H0-Testpfade — Entwicklung + Validierung

| part | indicator | statistic | median_obs | median_null | share_sig |
|---|---|---|---|---|---|
| dev | ADX | acf_nonoverlap_lag1 | -0,0394 | 0,0733 | 0 |
| dev | ADX | frac_abs_z_gt_thr | 0,0665 | 0,0452 | 0 |
| dev | ADX | mean_z | 0,253 | 0,00555 | 0 |
| dev | ADX | n_bh_discoveries | 0 | 0,19 | 0 |
| dev | BB | acf_nonoverlap_lag1 | 0,0224 | 0,043 | 0 |
| dev | BB | frac_abs_z_gt_thr | 0,0292 | 0,047 | 0 |
| dev | BB | mean_z | -0,148 | 0,00358 | 0 |
| dev | BB | n_bh_discoveries | 0 | 0,32 | 0 |
| dev | EMA | acf_nonoverlap_lag1 | 0,0743 | 0,049 | 0 |
| dev | EMA | frac_abs_z_gt_thr | 0,0316 | 0,0436 | 0 |
| dev | EMA | mean_z | -0,000205 | -0,0155 | 0 |
| dev | EMA | n_bh_discoveries | 0 | 0,08 | 0 |
| dev | MACD | acf_nonoverlap_lag1 | -0,00856 | -0,00119 | 0 |
| dev | MACD | frac_abs_z_gt_thr | 0,032 | 0,0454 | 0 |
| dev | MACD | mean_z | -0,0966 | -0,00622 | 0 |
| dev | MACD | n_bh_discoveries | 0 | 0,13 | 0 |
| dev | RSI | acf_nonoverlap_lag1 | 0,142 | 0,0776 | 0 |
| dev | RSI | frac_abs_z_gt_thr | 0,0299 | 0,0478 | 0 |
| dev | RSI | mean_z | -0,00971 | -0,0108 | 0 |
| dev | RSI | n_bh_discoveries | 0 | 0,12 | 0 |
| valid | ADX | acf_nonoverlap_lag1 | 0,00414 | 0,0735 | 0 |
| valid | ADX | frac_abs_z_gt_thr | 0,0821 | 0,0439 | 0 |
| valid | ADX | mean_z | 0,342 | -0,0118 | 0 |
| valid | ADX | n_bh_discoveries | 0 | 0,085 | 0 |
| valid | BB | acf_nonoverlap_lag1 | -0,0348 | 0,0351 | 0 |
| valid | BB | frac_abs_z_gt_thr | 0,0358 | 0,0473 | 0 |
| valid | BB | mean_z | -0,324 | -0,00517 | 0 |
| valid | BB | n_bh_discoveries | 0 | 0,15 | 0 |
| valid | EMA | acf_nonoverlap_lag1 | -0,0221 | 0,0485 | 0 |
| valid | EMA | frac_abs_z_gt_thr | 0,0287 | 0,0428 | 0 |
| valid | EMA | mean_z | 0,032 | -2,3e-05 | 0 |
| valid | EMA | n_bh_discoveries | 0 | 0,04 | 0 |
| valid | MACD | acf_nonoverlap_lag1 | -0,0509 | 0,00249 | 0 |
| valid | MACD | frac_abs_z_gt_thr | 0,0342 | 0,0435 | 0 |
| valid | MACD | mean_z | -0,019 | -0,00411 | 0 |
| valid | MACD | n_bh_discoveries | 0 | 0,0667 | 0 |
| valid | RSI | acf_nonoverlap_lag1 | 0,0446 | 0,0766 | 0 |
| valid | RSI | frac_abs_z_gt_thr | 0,0364 | 0,0467 | 0 |
| valid | RSI | mean_z | 0,0306 | -0,00583 | 0 |
| valid | RSI | n_bh_discoveries | 0 | 0,08 | 0 |

Kombinationen Serie × Familie mit ≥ 1 BH-signifikantem rollierenden Fenster: 19 von 150; kleinster p-Wert der Anzahl gegenüber H0: 0,0645.


### Information: Z (bereinigt) vs. S (Fensterstatistik) vs. Rohindikator — Entwicklung + Validierung

| part | indicator | variable | target | median_mi_mbit | share_sig |
|---|---|---|---|---|---|
| dev | ADX | S (window statistic) | ret | 0,483 | 31,1 % |
| dev | ADX | S (window statistic) | rv | 5,25 | 73,3 % |
| dev | ADX | S (window statistic) | sign | 0,000819 | 0,0 % |
| dev | ADX | Z (null-adjusted) | ret | 0,422 | 37,8 % |
| dev | ADX | Z (null-adjusted) | rv | 4,57 | 62,2 % |
| dev | ADX | Z (null-adjusted) | sign | -0,00221 | 0,0 % |
| dev | ADX | raw indicator | ret | 0,97 | 60,0 % |
| dev | ADX | raw indicator | rv | 7,76 | 82,2 % |
| dev | ADX | raw indicator | sign | 0,0212 | 15,6 % |
| dev | BB | S (window statistic) | ret | 1,11 | 44,4 % |
| dev | BB | S (window statistic) | rv | 31,3 | 86,7 % |
| dev | BB | S (window statistic) | sign | 0,0272 | 15,6 % |
| dev | BB | Z (null-adjusted) | ret | 0,633 | 40,0 % |
| dev | BB | Z (null-adjusted) | rv | 22,8 | 75,6 % |
| dev | BB | Z (null-adjusted) | sign | 0,00347 | 6,7 % |
| dev | BB | raw indicator | ret | 3,43 | 62,2 % |
| dev | BB | raw indicator | rv | 19,5 | 86,7 % |
| dev | BB | raw indicator | sign | 0,00417 | 24,4 % |
| dev | EMA | S (window statistic) | ret | 1,18 | 55,6 % |
| dev | EMA | S (window statistic) | rv | 9,04 | 71,1 % |
| dev | EMA | S (window statistic) | sign | 0,328 | 35,6 % |
| dev | EMA | Z (null-adjusted) | ret | 1,2 | 51,1 % |
| dev | EMA | Z (null-adjusted) | rv | 9,15 | 66,7 % |
| dev | EMA | Z (null-adjusted) | sign | 0,213 | 37,8 % |
| dev | EMA | raw indicator | ret | 8,56 | 75,6 % |
| dev | EMA | raw indicator | rv | 12,9 | 80,0 % |
| dev | EMA | raw indicator | sign | 1,63 | 62,2 % |
| dev | MACD | S (window statistic) | ret | 0,246 | 24,4 % |
| dev | MACD | S (window statistic) | rv | -0,0514 | 13,3 % |
| dev | MACD | S (window statistic) | sign | 0,0203 | 2,2 % |
| dev | MACD | Z (null-adjusted) | ret | 0,15 | 26,7 % |
| dev | MACD | Z (null-adjusted) | rv | 0,414 | 26,7 % |
| dev | MACD | Z (null-adjusted) | sign | 0,00492 | 13,3 % |
| dev | MACD | raw indicator | ret | 2,74 | 60,0 % |
| dev | MACD | raw indicator | rv | 4,95 | 80,0 % |
| dev | MACD | raw indicator | sign | 0,432 | 51,1 % |
| dev | RSI | S (window statistic) | ret | 1,54 | 55,6 % |
| dev | RSI | S (window statistic) | rv | 11,4 | 71,1 % |
| dev | RSI | S (window statistic) | sign | 0,179 | 42,2 % |
| dev | RSI | Z (null-adjusted) | ret | 1,63 | 53,3 % |
| dev | RSI | Z (null-adjusted) | rv | 11,5 | 66,7 % |
| dev | RSI | Z (null-adjusted) | sign | 0,203 | 35,6 % |
| dev | RSI | raw indicator | ret | 6,83 | 73,3 % |
| dev | RSI | raw indicator | rv | 8,36 | 73,3 % |
| dev | RSI | raw indicator | sign | 1,36 | 60,0 % |


### Out-of-Sample: Anteil nützlicher Vergleiche — Entwicklung + Validierung

| mode | kind | target | useful | med_dr2_bp |
|---|---|---|---|---|
| walkforward | IND | ret | 14,1 % | -3,12 |
| walkforward | IND | rv | 48,3 % | 0,849 |
| walkforward | IND | sign | 34,4 % | -1,43 |
| walkforward | S | ret | 0,8 % | -0,658 |
| walkforward | S | rv | 27,5 % | -0,0658 |
| walkforward | S | sign | 9,1 % | -0,547 |
| walkforward | Z | ret | 0,8 % | -0,697 |
| walkforward | Z | rv | 26,4 % | -0,0699 |
| walkforward | Z | sign | 9,3 % | -0,485 |
| walkforward | Z / IND | ret | 2,7 % | -0,781 |
| walkforward | Z / IND | rv | 28,8 % | -0,0649 |
| walkforward | Z / IND | sign | 9,1 % | -0,491 |


### Als Strategiefilter — Entwicklung + Validierung

| Regel | Segment | Median Sharpe netto ungefiltert | Median Sharpe netto gefiltert | Filter besser (Anzahl Serien) | Serien | Median Exposure gefiltert |
|---|---|---|---|---|---|---|
| EMA_CROSS | dev | 0,248 | 0 | 9 | 15 | 0,155 |
| EMA_CROSS | valid | -1,29 | -0,623 | 8 | 15 | 0,157 |
| MACD | dev | -1,24 | -0,55 | 11 | 15 | 0,088 |
| MACD | valid | -1,84 | -0,342 | 11 | 15 | 0,0808 |
| ADX_TREND | dev | -0,655 | -1,12 | 7 | 15 | 0,0605 |
| ADX_TREND | valid | -1,86 | -0,454 | 11 | 15 | 0,0613 |
| RSI_MR | dev | -0,727 | -0,295 | 11 | 15 | 0,0131 |
| RSI_MR | valid | -0,0768 | 0 | 8 | 15 | 0,0079 |
| BB_BREAKOUT | dev | -0,841 | -0,577 | 12 | 15 | 0,0461 |
| BB_BREAKOUT | valid | -3,26 | -1,31 | 11 | 15 | 0,0573 |


### Häufigkeit und Persistenz ungewöhnlicher Zustände vs. H0-Testpfade — Holdout

| part | indicator | statistic | median_obs | median_null | share_sig |
|---|---|---|---|---|---|
| holdout | ADX | acf_nonoverlap_lag1 | 0,0104 | 0,0696 | 0 |
| holdout | ADX | frac_abs_z_gt_thr | 0,0713 | 0,0444 | 0 |
| holdout | ADX | mean_z | 0,237 | 0,00452 | 0 |
| holdout | ADX | n_bh_discoveries | 0 | 0,1 | 0 |
| holdout | BB | acf_nonoverlap_lag1 | -0,071 | 0,037 | 0 |
| holdout | BB | frac_abs_z_gt_thr | 0,031 | 0,046 | 0 |
| holdout | BB | mean_z | -0,203 | -0,00764 | 0 |
| holdout | BB | n_bh_discoveries | 0 | 0,19 | 0 |
| holdout | EMA | acf_nonoverlap_lag1 | -0,0133 | 0,0415 | 0 |
| holdout | EMA | frac_abs_z_gt_thr | 0,031 | 0,0431 | 0 |
| holdout | EMA | mean_z | -0,0556 | -0,0116 | 0 |
| holdout | EMA | n_bh_discoveries | 0 | 0,05 | 0 |
| holdout | MACD | acf_nonoverlap_lag1 | 0,00337 | 0,00125 | 0 |
| holdout | MACD | frac_abs_z_gt_thr | 0,0416 | 0,0449 | 0 |
| holdout | MACD | mean_z | -0,0528 | -0,00641 | 0 |
| holdout | MACD | n_bh_discoveries | 0 | 0,055 | 0 |
| holdout | RSI | acf_nonoverlap_lag1 | 0,0535 | 0,0657 | 0 |
| holdout | RSI | frac_abs_z_gt_thr | 0,032 | 0,0484 | 0 |
| holdout | RSI | mean_z | -0,0843 | -0,00864 | 0 |
| holdout | RSI | n_bh_discoveries | 0 | 0,075 | 0 |

Kombinationen Serie × Familie mit ≥ 1 BH-signifikantem rollierenden Fenster: 11 von 75; kleinster p-Wert der Anzahl gegenüber H0: 0,099.


### Information: Z (bereinigt) vs. S (Fensterstatistik) vs. Rohindikator — Holdout

| part | indicator | variable | target | median_mi_mbit | share_sig |
|---|---|---|---|---|---|
| holdout | ADX | S (window statistic) | ret | 0,1 | 13,3 % |
| holdout | ADX | S (window statistic) | rv | 6,9 | 53,3 % |
| holdout | ADX | S (window statistic) | sign | -0,00111 | 2,2 % |
| holdout | ADX | Z (null-adjusted) | ret | 0,0827 | 13,3 % |
| holdout | ADX | Z (null-adjusted) | rv | 6,68 | 51,1 % |
| holdout | ADX | Z (null-adjusted) | sign | -0,00682 | 2,2 % |
| holdout | ADX | raw indicator | ret | 1,87 | 42,2 % |
| holdout | ADX | raw indicator | rv | 9,16 | 66,7 % |
| holdout | ADX | raw indicator | sign | -0,00652 | 4,4 % |
| holdout | BB | S (window statistic) | ret | 0,0664 | 2,2 % |
| holdout | BB | S (window statistic) | rv | 10,5 | 51,1 % |
| holdout | BB | S (window statistic) | sign | 0,0304 | 4,4 % |
| holdout | BB | Z (null-adjusted) | ret | 0,173 | 2,2 % |
| holdout | BB | Z (null-adjusted) | rv | 8,26 | 48,9 % |
| holdout | BB | Z (null-adjusted) | sign | -0,0168 | 2,2 % |
| holdout | BB | raw indicator | ret | 3,55 | 40,0 % |
| holdout | BB | raw indicator | rv | 13,2 | 66,7 % |
| holdout | BB | raw indicator | sign | -0,00106 | 2,2 % |
| holdout | EMA | S (window statistic) | ret | 0,388 | 31,1 % |
| holdout | EMA | S (window statistic) | rv | 5 | 51,1 % |
| holdout | EMA | S (window statistic) | sign | 0,109 | 24,4 % |
| holdout | EMA | Z (null-adjusted) | ret | 0,486 | 31,1 % |
| holdout | EMA | Z (null-adjusted) | rv | 6,06 | 46,7 % |
| holdout | EMA | Z (null-adjusted) | sign | 0,133 | 26,7 % |
| holdout | EMA | raw indicator | ret | 6,17 | 57,8 % |
| holdout | EMA | raw indicator | rv | 14,8 | 73,3 % |
| holdout | EMA | raw indicator | sign | 1,25 | 53,3 % |
| holdout | MACD | S (window statistic) | ret | 0,264 | 15,6 % |
| holdout | MACD | S (window statistic) | rv | 0,0291 | 4,4 % |
| holdout | MACD | S (window statistic) | sign | 0,00716 | 0,0 % |
| holdout | MACD | Z (null-adjusted) | ret | 0,298 | 8,9 % |
| holdout | MACD | Z (null-adjusted) | rv | 2,09 | 20,0 % |
| holdout | MACD | Z (null-adjusted) | sign | -0,0133 | 4,4 % |
| holdout | MACD | raw indicator | ret | 2,21 | 44,4 % |
| holdout | MACD | raw indicator | rv | 5,78 | 51,1 % |
| holdout | MACD | raw indicator | sign | 0,458 | 35,6 % |
| holdout | RSI | S (window statistic) | ret | 0,373 | 26,7 % |
| holdout | RSI | S (window statistic) | rv | 8,45 | 62,2 % |
| holdout | RSI | S (window statistic) | sign | 0,2 | 20,0 % |
| holdout | RSI | Z (null-adjusted) | ret | 0,325 | 26,7 % |
| holdout | RSI | Z (null-adjusted) | rv | 8,67 | 64,4 % |
| holdout | RSI | Z (null-adjusted) | sign | 0,237 | 24,4 % |
| holdout | RSI | raw indicator | ret | 4,82 | 60,0 % |
| holdout | RSI | raw indicator | rv | 11,7 | 73,3 % |
| holdout | RSI | raw indicator | sign | 1,2 | 48,9 % |


### Out-of-Sample: Anteil nützlicher Vergleiche — Holdout

| mode | kind | target | useful | med_dr2_bp |
|---|---|---|---|---|
| holdout | IND | ret | 1,1 % | -1,61 |
| holdout | IND | rv | 55,2 % | 8,13 |
| holdout | IND | sign | 20,8 % | -1,09 |
| holdout | S | ret | 1,1 % | -0,285 |
| holdout | S | rv | 16,0 % | -0,351 |
| holdout | S | sign | 3,5 % | -0,277 |
| holdout | Z | ret | 1,1 % | -0,269 |
| holdout | Z | rv | 16,3 % | -0,296 |
| holdout | Z | sign | 3,2 % | -0,304 |
| holdout | Z / IND | ret | 0,8 % | -0,965 |
| holdout | Z / IND | rv | 17,1 % | -0,269 |
| holdout | Z / IND | sign | 2,7 % | -0,404 |


### Als Strategiefilter — Holdout

| Regel | Segment | Median Sharpe netto ungefiltert | Median Sharpe netto gefiltert | Filter besser (Anzahl Serien) | Serien | Median Exposure gefiltert |
|---|---|---|---|---|---|---|
| EMA_CROSS | holdout | -1,41 | 0 | 11 | 15 | 0,134 |
| MACD | holdout | -2,84 | -1,85 | 12 | 15 | 0,0902 |
| ADX_TREND | holdout | -2,01 | -1,47 | 9 | 15 | 0,0549 |
| RSI_MR | holdout | -0,851 | -0,572 | 9 | 15 | 0,0258 |
| BB_BREAKOUT | holdout | -1,64 | -0,814 | 12 | 15 | 0,0549 |


## 10. Ergebnismatrix

| experiment | Zeilen | Anteil_BH_signifikant |
|---|---|---|
| A: Existenz | 18.720 | 31,9 % |
| A: Verteilungsabstand | 3.600 | 46,6 % |
| B: Mutual Information | 7.200 | 66,4 % |
| B: bedingte MI / Benchmark | 4.800 | 47,7 % |
| D: Out-of-Sample (Benchmark + Indikator vs. Benchmark) | 1.800 | 47,9 % |
| E: Handelsregel (dev) | 315 | 3,2 % |
| E: Handelsregel (holdout) | 315 | 0,0 % |
| E: Handelsregel (valid) | 315 | 0,0 % |


| Kategorie | Anzahl |
|---|---|
| Abweichung gegenüber einzelnen anspruchsvolleren Nullmodellen | 9.544 |
| Unzureichende statistische Teststärke | 4.448 |
| Keine belastbare Abweichung nachweisbar | 2.464 |
| Abweichung nur gegenüber einfachen Nullmodellen | 1.632 |
| Robuste Abweichung gegenüber anspruchsvolleren Nullmodellen | 632 |
| Zusätzlicher prognostischer Nutzen | 388 |


## 11. Antworten auf die Forschungsfragen
**Befund:** Die fünf Indikatoren erzeugen ihre bekanntesten „Signale“ — Trendphasen, Unterstützungen, überkaufte Zonen, Ausbrüche — in nahezu gleicher Häufigkeit auch auf Zufallsreihen. Was über realistische Nullmodelle hinaus robust bleibt, ist kurzfristige Mikrostruktur auf 5-Minuten-Daten und Information über künftige *Volatilität*. Information über künftige *Richtung* ist winzig, steckt größtenteils schon in vergangenen Renditen und überlebt keine Transaktionskosten.

- **41 %** — der Zeit zeigt der ADX „Trend“ (> 25) schon im Gauß-Random-Walk (real 49 %)

- **6 von 2 340** — Statistiken streng robust gegen alle anspruchsvollen Nullmodelle und im Holdout repliziert — alle auf 5m

- **+26 bp** — medianer Zusatz-R²_OS für Volatilität im Holdout (192 von 450 Vergleichen nützlich)

- **0 von 105** — Handelsregeln im Holdout mit BH-signifikantem Netto-Timing-Alpha

### 1. Welche Indikatoren erzeugen vergleichbare Muster auf realen und zufälligen Zeitreihen?

Alle fünf, und zwar bei den Mustern, mit denen sie üblicherweise interpretiert werden (Median über 15 Serien, Entwicklungsdaten):

- **ADX**: Zeitanteil ADX > 25 real 49,5 %, im Gauß-Random-Walk (M0) 40,8 %, in der reinen Permutation der echten Renditen (M1) 50,8 %. Die „Trendhäufigkeit“ wird also schon von der Renditeverteilung (fette Ränder) ohne jede zeitliche Abhängigkeit erzeugt. Nach einer ADX-Kreuzung über 25 bewegt sich der Kurs in 48 % der Fälle in DI-Richtung.

- **EMA**: Die Wahrscheinlichkeit, dass ein EMA20-„Support/Widerstand“ fünf Kerzen hält, ist real 38,6 % und im Random Walk 39,0 %. Der Zeitanteil der Bull-Ausrichtung (Kurs > EMA20 > EMA50 > EMA200) liegt real bei 25,7 %, im Random Walk bei 24,9 %.

- **RSI**: Zeitanteil RSI > 70 real 4,6 %, Random Walk 4,9 %. Die Erholung nach Verlassen von < 30 (Anstieg in 10 Kerzen) gelingt real in 50,9 %, unter allen Nullmodellen in 49,7–51,4 %.

- **MACD**: 77 Signalkreuzungen je 1 000 Kerzen real, 82 im Random Walk; Trefferquote der Aufwärtskreuzung 50,3 % real vs. 49–51 % unter allen Nullmodellen. Signal-Kreuzung und Vorzeichenwechsel des Histogramms sind mathematisch identisch, ebenso EMA-Steigungswechsel und Kurskreuzung des EMA.

- **Bollinger**: 30 Ausbrüche über das obere Band je 1 000 Kerzen real, 32 im Random Walk. Nach einer Bandbreiten-Kompression folgt in 97 % der Fälle binnen 20 Kerzen ein Schluss außerhalb der Bänder — im Random Walk ebenfalls 97,6 %. Der „Squeeze kündigt Ausbruch an“ ist damit eine Eigenschaft der Konstruktion.

Auf **Tagesdaten** ist praktisch nichts von den Nullmodellen unterscheidbar: je nach Nullmodell werden höchstens 11 % der Statistiken abgelehnt, 359 von 468 Fällen fallen in die Kategorie „unzureichende Teststärke“. Das ist kein Beleg für Zufälligkeit, sondern dafür, dass drei bis fünf Jahre Tageskerzen für diese Fragen zu wenig Information enthalten.

### 2. Welche Strukturen verschwinden mit realistischeren Nullmodellen?

Der Anteil BH-signifikanter Statistiken fällt entlang der Hierarchie: gegen M0/M1 je nach Familie 37–61 %, gegen GARCH (M3) 18–51 %, gegen IAAFT (M5) 41–56 %, gegen den Block-Bootstrap mit 100 Kerzen (M2_L100) nur noch 5–23 % und mit 500 Kerzen 0–7 %. Was reale Kurse von Zufallsreihen unterscheidet, sind also Abhängigkeiten kürzer als etwa 100 Kerzen (Volatilitätscluster, kurzfristige Renditeabhängigkeit, Intraday-Muster) — nicht die langen Trends, die EMA200, MACD oder ADX suggerieren. Mit wachsender Zeitebene verschwinden die Abweichungen fast vollständig (Ablehnung gegen M3: 5m 70 %, 15m 59 %, 1h 30 %, 4h 12 %, 1d 3 %).

### 3. Welche Strukturen bleiben robust bestehen?

79 von 2 340 Fällen (Serie × Statistik) sind gegen alle vier anspruchsvollen Nullmodelle mit gleichem Vorzeichen abgelehnt: 71 auf 5m, 7 auf 15m, 1 auf 1h, keiner auf 4h oder 1d. Sechs davon sind **streng robust** (BY-signifikant gegen alle und im Holdout repliziert), alle auf 5m: geringere Entropie und Entropierate der RSI-Zustände (BTC, ETH), geringere Streuung von Bollinger-%B (ETH, SOL) und geringere Streuung der EMA200-Steigung (SOL). Inhaltlich zeigen die robusten Abweichungen dasselbe Bild: Auf 5m ist der reale Markt „zappeliger“ als jedes Nullmodell — mehr EMA-Kreuzungen, kürzere Trendphasen, RSI und %B konzentrierter um die Mitte. Der Mechanismus ist nicht identifiziert; naheliegende Kandidaten sind Mikrostruktur (Bid-Ask-Bounce, negative Autokorrelation erster Ordnung) und die Intraday-Saisonalität, die kein Nullmodell enthält.

Replikation insgesamt: Von allen in der Entwicklung BH-abgelehnten Tests waren im Holdout 65 % erneut mit p < 0,05 abgelehnt (Basisrate bei nicht abgelehnten 15 %), 90 % mit gleichem Vorzeichen — auf 5m 77 %, 15m 69 %, 1h 55 %, 4h 31 %, 1d 14 %.

### 4. Welche Indikatoren liefern prognostischen Nutzen gegenüber einfachen Benchmarks?

- **Renditehöhe: keiner.** Nur 2 von 450 Vergleichen (Benchmark + Indikator vs. Benchmark) sind in Walk-Forward *und* Holdout nützlich.

- **Richtung: kaum.** Es gibt eine replizierte konträre Struktur auf kurzen Zeitebenen: Nach RSI > 70, Bull-Ausrichtung, ADX-Aufwärtstrend oder einem Schluss über dem oberen Band steigt der Kurs in den nächsten 5 Kerzen seltener, nach den Gegenstücken häufiger (Holdout 5m: −2,6 bis −6,5 bzw. +2,7 bis +5,5 Prozentpunkte). Die Zustandseffekte korrelieren zwischen Entwicklung und Holdout mit 0,95 (5m), 0,88 (15m) und 0,67 (1h). Diese Information steckt aber fast vollständig schon in vergangenen Renditen: Zusatznutzen in 73 von 450 Vergleichen, nur auf 5m/15m/1h, medianer ΔR²_OS +0,5 bp, AUC 0,5267 → 0,5275. Das in der Entwicklung sichtbare Momentum-Muster auf 4h/1d repliziert im Holdout nicht (Korrelation −0,36 bzw. −0,05).

- **Volatilität: ja, EMA-, Bollinger- und RSI-Merkmale.** 192 von 450 Vergleichen sind in Walk-Forward und Holdout nützlich, medianer ΔR²_OS +29 bp bzw. +26 bp über einer HAR-artigen Benchmark mit R² ≈ 37 %; am stärksten die EMA-Familie (68 % der Vergleiche), MACD und ADX deutlich schwächer. Ein Teil davon ist reine Volatilitätspersistenz: Unter GARCH-Surrogaten tragen dieselben Indikatoren ebenfalls Volatilitätsinformation, unter der Permutation nicht.

- **Informationsgehalt:** Die bias-korrigierte MI zwischen Indikator und Richtung liegt im Median bei 0,1–0,9 Millibit — weniger als 0,1 % der Unsicherheit eines Münzwurfs. Gemäß Data-Processing-Ungleichung sind die Indikatoren eine verlustbehaftete Kompression ihrer Eingangsdaten: Für Volatilität erreicht das Modell mit Rohdaten-Lags (RICH) im Holdout R² 39 %, die Indikatoren allein 7,6 %; für Rendite und Richtung ist keines der Modelle besser als der Mittelwert (RICH überanpasst).

### 5. Welche Effekte bleiben nach Transaktionskosten ökonomisch relevant?

Keiner. Im Holdout erfüllt keine der 105 Regel-Serien-Kombinationen das präregistrierte Kriterium (Netto-Timing-Alpha > 0 und BH-signifikant gegen M1, M2_L100 und M3). Roh (p < 0,05 gegen alle drei Nullmodelle) sind es zwei — EMA-Trend und EMA-Crossover auf BTC 1d —, so viele, wie der Zufall erwarten lässt; ihre Netto-Sharpe war negativ (−0,4 bzw. −0,5), sie verloren im Bärenmarkt 2025–26 nur weniger als Buy & Hold (Sharpe −2,7). In der Entwicklung (2017–2022) wirkten Trendregeln auf 4h/1d profitabel, in der Validierung 2023–24 war kein einziges Timing-Alpha gegen M1 oder M3 signifikant (gegen M2_L100 roh 2 von 105) und alle Regeln lagen im Median unter Buy & Hold. Auf 5m/15m zerstören Umschläge von 700–8 500 Positionswechseln pro Jahr jedes Bruttosignal (Netto-Sharpe −1 bis −30) — auch die real vorhandene konträre Struktur.

### 6. Sind nullmodellbereinigte Indikatoren informativer oder nützlicher?

Nein. Die Diagnose-Indikatoren sind sauber kalibriert (unter GARCH-Testpfaden 4,3–4,8 % |Z| > 1,96), aber reale Reihen zeigen nicht häufiger ungewöhnliche Zustände: Zwar überleben in 19 von 150 (Entwicklung/Validierung) bzw. 11 von 75 (Holdout) Kombinationen aus Serie und Familie einzelne rollierende Fenster die BH-Korrektur, ihre Zahl ist aber überall mit den GARCH-Testpfaden vereinbar (kleinstes p 0,065 bzw. 0,099). Z trägt weniger Information als der Rohindikator (Richtung im Holdout z. B. EMA 0,13 vs. 1,25 Millibit), ist out-of-sample in 3 % (Richtung) bzw. 16 % (Volatilität) der Vergleiche nützlich gegenüber 21 % bzw. 55 % für die Rohindikatoren, und verbessert als Strategiefilter die Netto-Sharpe nur, weil das Exposure auf 3–13 % sinkt — kein gefilterter Median wird positiv. Die bereinigte Sicht ist trotzdem lehrreich: Sie zeigt direkt, dass die meisten „auffälligen“ Indikatorzustände unter vergleichbaren stochastischen Bedingungen gewöhnlich sind.

### 7. Welche Behauptungen der technischen Analyse werden gestützt, widerlegt oder bleiben unentscheidbar?

| Behauptung | Urteil | Beleg |
|---|---|---|
| ADX > 25 kennzeichnet einen Trend | widerlegt als Unterscheidungsmerkmal | 41 % der Zeit im Random Walk, 51 % bei permutierten Renditen; Fortsetzung in DI-Richtung 48 % |
| EMAs wirken als Unterstützung/Widerstand | widerlegt | Halte-Wahrscheinlichkeit real 38,6 % = Random Walk 39,0 % |
| Bollinger-Squeeze kündigt einen Ausbruch an | trivial wahr, nicht informativ | 97 % real, 97,6 % im Random Walk |
| RSI > 70 / < 30: überkauft / überverkauft → Umkehr | intraday gestützt (Richtungswahrscheinlichkeit), ökonomisch widerlegt; 4h/1d unentscheidbar | repliziert 5m–1h, aber kaum Zusatzinformation gegenüber vergangenen Renditen; RSI-Mean-Reversion-Regel netto negativ |
| Trendsignale (MACD > 0, EMA-Ausrichtung, ADX-Trend, Band-Ausbruch) → Fortsetzung | intraday widerlegt (Gegenrichtung, repliziert); 4h/1d unentscheidbar | Momentum auf 4h/1d nur in der Entwicklung, nicht im Holdout |
| Indikatoren enthalten Information über künftige Volatilität | gestützt | Walk-Forward und Holdout, +26 bp ΔR²_OS über HAR-Benchmark; teils GARCH-Persistenz |
| Indikatorregeln sind nach Kosten profitabel | nicht gestützt | 0 BH-signifikante Netto-Timing-Alphas im Holdout; nicht bewiesen ist, dass es unmöglich ist |

Alle Aussagen sind modellrelativ (Nullmodell, Kostenannahmen, lineare Prognosemodelle) und gelten für drei große Krypto-Assets auf einer Börse. Ablehnungen eines Nullmodells identifizieren keinen Marktmechanismus; Nicht-Ablehnungen bei geringer Teststärke sind keine Belege für Abwesenheit.


## 12. Protokoll
- Präregistrierung: Konfigurations-Hash `42e52b7dadeb16d7…`, Code-Commit `930b3b66c3`.

- Amendment 2026-12-01T04:14:00Z: splits.min_train_bars 1500 -> 500 so that daily walk-forward folds are estimable (technical feasibility, seen only in the smoke test) criterion 'predictive_value': Clark-West one-sided p (BH over all comparisons of a run) < 0.05 AND realised OOS Delta R^2 > 0, both in walk-forward AND holdout. Reason: the CW statistic tests population-level nested predictability and can be significant while the realised forecast is worse. Experiment B conditioning strata: sign/ret targets B = tercile(cum20) x tercile(ret1) x tercile(log RV20/RV100) (27 strata); absret/rv targets B = quintile(log RV20) x tercile(log RV20/RV100) (15 strata) Experiment B 'MI under H0': predictive.mi_null_counts surrogates of M1 and M3 per series Experiment E null models: M1, M2_L100, M3 with economic.n_sim_null=500 surrogates per series and segment Experiment F: nulladj.n_null_paths H0 test paths per series and segment; strategy filters as in exp_f.FILTER_RULES sign target in Experiment D is modelled with a linear probability model (ridge), evaluated by Brier score / AUC / log-loss

- Amendment 2026-12-01T04:19:52+00:00: Experiment A p-values: where fewer than 10 null values are as extreme as the observation, the tail probability is estimated by a generalised Pareto fit to the most extreme 10% of the null distribution (Knijnenburg et al. 2009). Reason: on the POS_REGIME control 41% of raw p-values under M3 were < 0.05 but BH rejected 0% because empirical p-values cannot fall below 2/(N+1). Empirical p-values are reported alongside (column p_value_empirical). Experiment B CMI null: circular shifts of X against the aligned (Y, B) instead of local permutation within B strata. Reason: the local permutation null produced 32-76% BH-significant CMI values on the iid negative control (anti-conservative under overlapping/autocorrelated targets). The shift null is conservative; the primary test of incremental information is Experiment D. Control outputs are written to results/controls/* (tag) so that real-data files are not overwritten.

- Holdout-Freigabe 2026-12-01T06:20:36+00:00, eingefrorener Commit `8c2e0541c8`.

- Nach dem Freeze (2026-12-01T14:54:58+00:00): The Experiment A development-data analysis file had been produced by a process started before amendment 2 and therefore contained empirical p-values only. After the holdout run, the unchanged development checkpoints were re-analysed with the frozen code (commit recorded in holdout_unlock); no simulation was re-run and no method was changed. Report/presentation code (src/tifals/report) and the storage format of a development-only table were edited after the freeze; no analysis code was changed.

