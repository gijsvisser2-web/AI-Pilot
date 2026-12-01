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
