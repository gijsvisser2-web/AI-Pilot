# AI-Pilot

Werkplek met tekstbronnen voor AI-adoptie: opdrachtenkaarten, plannen en workshopontwerpen in Markdown of YAML.

**Deze repo is publiek.** Zet hier nooit persoons- of bedrijfsdata. Binaire bestanden (pptx, pdf, xlsx) en niet-publieke stukken staan in de projectbestanden, niet hier.

## Indeling

| Map | Inhoud |
|---|---|
| `Adoptiepilots/` | Per afdeling een submap (`HR People/`, `Customer Care/`, `Finance/`, ...) |
| `Champions netwerk/` | Uitbreiden en professionaliseren van het AI champions netwerk |
| `Cowork pilot/` | Cowork-pilot |
| `Workshops plank/` | Ontwerpen die nog niet zijn ingezet |
| `Snabbels/` | Losse klussen |
| `Kennis & sjablonen/` | Sjablonen, skills, handleidingen; `Pressure cooker/` is het sjabloon voor een adoptietraject |
| `Professional Gijs/` | Eigen ontwikkeling |
| `Archief/` | Afgerond werk |

De projectbestanden volgen dezelfde indeling.

## Streamlit-apps (root)

De apps en hun YAML-bestanden blijven in de root. Ze zijn live gekoppeld via hun bestandsnaam (`app.py`, `sessie2.py`, `sessie3.py`, `mail3.py`); verplaatsen breekt de links die deelnemers gebruiken. Verplaats ze pas als de deployments worden omgezet.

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
