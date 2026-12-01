# AI-Pilot
Pilot copilot

## Kickoff (app.py)
- `kickoff_basis.yaml`: de route, prompts en uitleg. Verbeteringen aan de kickoff doe je hier.
- `kickoff_<afdeling>.yaml`: alleen wat per afdeling verschilt, vooral voorbeelden. Ontbreekt een regel, dan geldt de basis.
- Link: `?pilot=<afdeling>`, bijvoorbeeld `?pilot=hr`. Zonder `?pilot=` laadt `kickoff_cc.yaml`.

### Nieuwe afdeling
1. Kopieer `kickoff_hr.yaml` naar `kickoff_<afdeling>.yaml` (kleine letters, geen spaties).
2. Vervang de voorbeelden en de naam van het systeem (`extern`). Laat weg wat niet anders is.
3. Open de app met `?pilot=<afdeling>`.

`app.py` hoeft hiervoor niet te veranderen.

## Sessie 2 (sessie2.py)
Zelfde opbouw als de kickoff.
- `sessie2_basis.yaml`: de route, prompts en uitleg.
- `sessie2_<afdeling>.yaml`: alleen wat per afdeling verschilt. `gegevens` vult `{gegevens}` in, bijvoorbeeld "klantgegevens".
- Heeft het systeem van de afdeling eigen AI? Zet dan een blok `tools` en de teksten met `_sf` in het afdelingsbestand. Zie `sessie2_cc.yaml`.
- Nieuwe afdeling: kopieer `sessie2_hr.yaml` en vervang de voorbeelden.
