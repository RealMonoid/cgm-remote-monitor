# tifals — Empirische Falsifikation klassischer technischer Indikatoren

Reproduzierbares Python-Forschungsframework zur Frage:

> Erkennen technische Indikatoren tatsächlich vorhandene Marktstrukturen oder erzeugen sie lediglich
> mathematisch bedingte Muster, die auch auf stochastischen Zeitreihen auftreten?

Untersucht werden EMA (20/50/200), RSI (14), MACD (12/26/9), Bollinger-Bänder (20, 2σ) und ADX (14) auf
Binance-Spot-OHLCV von BTCUSDT, ETHUSDT und SOLUSDT in 5m, 15m, 1h, 4h und 1d — gegen eine Hierarchie
stochastischer Nullmodelle, mit Informationsmaßen, strenger Out-of-Sample-Validierung, Kostenrechnung und
nullmodellbereinigten Diagnose-Indikatoren. Weder Wirksamkeit noch Nutzlosigkeit wird vorausgesetzt;
negative Ergebnisse sind vollwertige Ergebnisse.

**Bericht:** [`report/report.html`](report/report.html) (eigenständige HTML-Datei, Abbildungen eingebettet,
helles und dunkles Design). **Alle Zahlen ausführlich:** [`report/ERGEBNISSE.md`](report/ERGEBNISSE.md)
(erzeugt mit `python scripts/write_results_md.py`). **Ergebnismatrix:** `results/result_matrix.csv` / `.parquet`.

## Ergebnisse in Kürze (alle Experimente ausgeführt, inkl. einmaligem Holdout 2025-01-01 bis 2026-11-30)

| Forschungsfrage | Antwort (Details und Zahlen im Bericht) |
|---|---|
| Gleiche Muster auf realen und zufälligen Reihen? | Ja, für die typischen Interpretationen aller fünf Indikatoren: ADX > 25 („Trend“) 41 % der Zeit im Gauß-Random-Walk (real 49 %, Permutation 51 %); EMA-„Support“ hält real 38,6 % vs. 39,0 % im Random Walk; RSI > 70 4,6 % vs. 4,9 %; Signal-Trefferquoten 48–51 % real wie unter allen Nullmodellen. Auf 1d ist praktisch nichts unterscheidbar (meist zu geringe Teststärke). |
| Was verschwindet bei realistischeren Nullmodellen? | Ablehnungsanteile fallen von 37–61 % (M0/M1) auf 5–23 % (Block-Bootstrap L=100) und 0–7 % (L=500): reale Abweichungen sind kurzreichweitig (< ~100 Kerzen), nicht die langen Trends der Indikatoren. |
| Was bleibt robust? | 79 von 2 340 Fällen gegen alle anspruchsvollen Nullmodelle (71 auf 5m), 6 streng robust (BY + Holdout), alle 5m: kurzfristige Mean Reversion (RSI-Entropie, %B-Streuung). |
| Prognostischer Zusatznutzen ggü. Benchmark? | Rendite: nein (2/450). Richtung: replizierte, aber winzige konträre Struktur intraday, kaum über vergangene Renditen hinaus (AUC 0,5267 → 0,5275). Volatilität: ja, 192/450 Vergleiche, +26 bp ΔR²_OS im Holdout (v. a. EMA, Bollinger, RSI). |
| Ökonomisch nach Kosten? | Nein: 0 von 105 Regel-Serien mit BH-signifikantem Netto-Timing-Alpha im Holdout. |
| Nullmodellbereinigte Indikatoren besser? | Nein: kalibriert, aber weniger informativ als Rohindikatoren; als Filter nur weniger Handel. |

## Rechenumfang (tatsächlich ausgeführt)

* Experiment A: 1 000 Surrogate je Serie und Nullmodell (4h/1d: 10 000), 8 Nullmodelle, Entwicklungs- und Holdout-Segment,
  plus 200 Block-Bootstrap-Replikationen: zusammen ≈ 1,18 Mio. simulierte OHLC-Pfade
  (Entwicklung 7 943 s, Holdout 4 929 s Wandzeit auf 4 Kernen).
* Experiment E: 500 Surrogate je Serie, Segment und Nullmodell (M1, M2_L100, M3). Kontrollen: 300 je Nullmodell.
* Nicht ausgeführt: 10 000 Surrogate für 5m–1h (Rechenzeit; 1 000 verwendet), nichtlineare Prognosemodelle in D.

## Inhalt

```
config/default.yaml          vorab festgelegte Parameter, Ereignisse, Nullmodelle, Splits, Schwellen
config/smoke.yaml            kleiner technischer Smoke-Test (eigene Ordner)
src/tifals/
  data/binance.py            Download data.binance.vision (+ SHA-256), REST-Gegenprobe, Cache
  data/validate.py           Duplikate, Zeitstempel, Lücken, unvollständige Kerzen, OHLC-Konsistenz, Ausreißer
  data/store.py              Splits + Holdout-Sperre (TIFALS_UNLOCK_HOLDOUT)
  indicators/core.py         Numba-Implementierungen (TA-Lib-identisch), Normalisierung
  indicators/stats_vector.py 156 vorab definierte Ereignis-/Zustandsstatistiken + 10 Wertverteilungen
  nulls/models.py            M0..M5, konsistente synthetische OHLC-Kerzen, IAAFT, (GJR-)GARCH-t
  nulls/validate.py          was jedes Nullmodell erhält / zerstört
  stats/montecarlo.py        MC-p-Werte (+GPD-Tail), Effektgrößen, W1/KS/JSD, BH/BY, Bootstrap-KI
  stats/info.py              MI / CMI mit Surrogat-Biaskorrektur
  experiments/engine.py      parallele Monte-Carlo-Engine mit Checkpoints und deterministischen Seeds
  experiments/exp_a.py       A: Existenz statistischer Strukturen + Klassifikation
  experiments/exp_b.py       B: bedingte Erwartungswerte, MI, CMI
  experiments/exp_d.py       D: Walk-Forward (Purging), Holdout, Clark-West
  experiments/exp_e.py       E: vorab definierte Long/Flat-Regeln, Kosten, Timing-Alpha vs. Nullmodelle
  experiments/exp_f.py       F: nullmodellbereinigte Indikatoren (Z, Perzentil), Persistenz, Filter
  experiments/controls.py    negative und positive Kontrollen mit bekanntem DGP
  report/                    Ergebnismatrix, Abbildungen, HTML-Bericht
scripts/download_data.py     Daten laden + validieren
scripts/run.py               alle Stufen (preregister, A, validate, controls, B, D, E, F, report)
scripts/run_development.sh   Entwicklungsphase (ohne Holdout)
scripts/run_final_holdout.sh einmaliger, eingefrorener Holdout-Lauf
tests/                       pytest: Indikatoren vs. TA-Lib/ta, Look-ahead, Nullmodelle, Inferenz
results/                     CSV/Parquet-Ergebnisse, Präregistrierung, Datenqualität
report/                      report.html, Abbildungen (PNG, hell/dunkel), Schlussfolgerungen
```

## Installation und Ausführung

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt            # requirements-lock.txt: exakt verwendete Versionen
python scripts/download_data.py            # ~1,6 Mio. Kerzen, idempotent (lokaler Cache unter data/)
python -m pytest -q tests                  # 17 Tests
python scripts/run.py --config config/smoke.yaml A --timeframes 1d   # optionaler Smoke-Test
python scripts/run.py preregister
python scripts/run.py A --part dev
bash scripts/run_development.sh            # Kontrollen, Surrogat-Validierung, B, D, E, F (ohne Holdout)
bash scripts/run_final_holdout.sh          # setzt TIFALS_UNLOCK_HOLDOUT=1, nur einmal am Ende
python scripts/run.py report               # Ergebnismatrix + report/report.html
```

Alle Monte-Carlo-Läufe schreiben Chunk-Checkpoints (`checkpoints/`), sodass abgebrochene Läufe fortgesetzt
werden. Seeds werden deterministisch aus (Master-Seed, Experiment, Asset, Zeitebene, Segment, Modell,
Simulationsindex) abgeleitet; Ergebnisse hängen nicht von der Zahl der Prozesse ab.

## Daten

* Primärquelle: Binance-Bulk-Archive `data.binance.vision` (Monats-ZIPs + Tages-ZIPs des laufenden Monats),
  jede Datei per SHA-256-`.CHECKSUM` verifiziert. Liste der Archive über das öffentliche S3-Listing.
* Gegenprobe: die letzten 1 000 Kerzen jeder Serie über die REST-Spiegelung `data-api.binance.vision`
  (identisch, max. relative Abweichung 0).
* **Einschränkung:** `api.binance.com` antwortet aus der Ausführungsumgebung mit HTTP 451 (Geoblocking);
  die offiziellen Spiegel liefern dieselben Marktdaten.
* Zeitraum: Listing (BTC/ETH 2017-08-17, SOL 2020-08-11) bis zur letzten abgeschlossenen Kerze vor
  `2026-12-01T00:00Z` (fixer Cutoff für Reproduzierbarkeit).
* Prüfungen (`results/data_quality/`): Mikrosekunden-Zeitstempel ab 2025 (umgerechnet), Duplikate,
  Rasterabweichungen (u. a. versetzte Kerzen nach dem Wartungsfenster 8./9.2.2018 und abgeschnittene Kerzen
  vor Wartungen — entfernt), unvollständige Kerzen, OHLC-Konsistenz, nicht-positive Preise, Platzhalter-Kerzen
  ohne Trades (entfernt), Lücken (dokumentiert, nie aufgefüllt; größte: 53,8 h im Februar 2018), Ausreißer
  (robuster z-Wert > 15, markiert, nicht entfernt), Konsistenz 5m → 15m/1h/4h/1d.
* Es werden keine Daten erfunden oder interpoliert.

## Methodik in Kürze

| Baustein | Umsetzung |
|---|---|
| Splits | Entwicklung bis 2022-12-31, Validierung 2023–2024, Holdout ab 2025-01-01 (technisch gesperrt) |
| Nullmodelle | M0 Gauß-RW, M1 Permutation, M2 Block-Bootstrap L∈{10,100,500}, M3 GARCH(1,1)-t, M4 GJR-GARCH(1,1)-t, M5 IAAFT; Kalibrierung nur auf Entwicklungsdaten |
| Synthetische OHLC | M1/M2/M5 bewegen echte Kerzen als Ganzes; M0/M3/M4 ziehen Kerzenformen konditional auf die standardisierte Rendite und skalieren mit lokaler Volatilität |
| Surrogate | 1 000 je Serie und Nullmodell (4h/1d: 10 000), gleiche Länge, gleicher Startkurs, gleiche Start-Varianz |
| A | 156 Statistiken (Verteilung, Häufigkeit, Dauer, ACF, Übergänge, Entropie, Extreme, Signal-„Erfolg“) + W1/KS/JSD; MC-p-Werte (GPD-Tail), z, Perzentil, Block-Bootstrap-KI, BH + BY, MDE-basierte Power-Kategorie, Holdout-Replikation |
| B | bedingte Erwartungswerte (HAC), bedingte Quantile, MI und CMI mit Surrogat-Biaskorrektur, MI unter Nullmodellen |
| C | Illusions-Tabelle (real vs. E_H0) und verblindete Chartvergleiche zufälliger Fenster |
| D | Walk-Forward 2021–2024 mit Purging, Holdout, genestete Modelle B0 ⊂ BENCH ⊂ BENCH+Indikator, RICH (Eingangsdaten-Proxy), Clark-West |
| E | 7 Long/Flat-Regeln, Ausführung nächste Eröffnung, 3 Kostenszenarien, Timing-Alpha vs. 500 Surrogate je Nullmodell |
| F | Z = (S − E_H0[S∣V])/SD_H0[S∣V] und Perzentil bzgl. M3, bedingt auf Volatilitätszustand; Persistenz, MI, OOS, Strategiefilter |
| Kontrollen | iid-Rauschen, GARCH, AR(1) ±0,05, Markov-Drift-Regime — gleiche Pipeline |

Präregistrierung und alle nachträglichen Änderungen (mit Zeitpunkt und Begründung) stehen in
`results/preregistration.json`.

## Lizenz / Haftung

Forschungscode ohne Anlageberatung. Eine profitable Regel wäre kein Kausalnachweis, eine unprofitable kein
Beweis fehlenden Informationsgehalts.
