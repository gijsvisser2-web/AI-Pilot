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
- Opbouw sinds december 2026: 5 delen (Waar ga je mee verder, Vraag kijk scherp aan, Leg vast wat werkte, Test, Bewaar en plan). Elk deel heeft een blok "Verder?" voor gevorderden. De teksten staan onder `delen`.
- `sessie2_cc.yaml` is van de oude opbouw (blok `stappen`, `tools`, `_sf`). De app leest daar nu alleen nog de algemene velden uit, zoals pilot, gegevens en codewoorden. Werk het bij voordat CC sessie 2 opnieuw doet.
- Nieuwe afdeling: kopieer `sessie2_hr.yaml` en vervang de voorbeelden.
