# AI-Pilot: projectinstructies voor Claude

## Wat dit project is
Een Streamlit-app voor trainingen rond AI-pilots (kickoff, sessie 2, sessie 3, workshop mail). Deelnemers vullen formulieren in, de app bouwt prompts en genereert een PDF. De app slaat niets op: invoer blijft in de sessie van de deelnemer.

## Entry points
Elk bestand is een eigen Streamlit-app. Start met `streamlit run <bestand>.py`.

| Bestand | Inhoud | Teksten uit |
|---|---|---|
| `app.py` | Kickoff-route: van resultaat naar taak | `inhoud.yaml` of `inhoud_<pilot>.yaml` |
| `sessie2.py` | Sessie 2: bouw je werkwijze | `inhoud_sessie2.yaml` of `inhoud_sessie2_<pilot>.yaml` |
| `sessie3.py` | Sessie 3: test en besluit | `inhoud_sessie3.yaml` |
| `mail3.py` | Workshop 3 Mail: gebruik elkaars oplossing | `inhoud_mail3.yaml` |

## Pilot-varianten
`?pilot=<naam>` achter de URL kiest een andere inhoudsbestand. Bestaat `inhoud_<naam>.yaml` niet, dan valt de app terug op het standaardbestand. Huidige varianten: `hr`. Customer Care is de standaard.

## Regels voor wijzigingen
- Teksten, prompts, tijden en codewoorden staan in de YAML-bestanden. Pas die aan, niet de Python-code, tenzij de structuur verandert.
- Placeholders zoals `{extern}`, `{functie}` of `{dataregel}` moeten in de code en de YAML consistent blijven. Controleer dit na elke wijziging.
- Een nieuwe pilot is een kopie van een bestaand `inhoud_*.yaml` met een nieuwe naam. Geen nieuwe code.
- Codewoorden en de naam van de trainer staan in de YAML-bestanden. Zet ze niet in deze instructies of in commits.
- Geen klantgegevens of echte namen van deelnemers in voorbeelden, tests of commits.

## Dependencies
`requirements.txt`: `streamlit`, `pyyaml`, `fpdf2`. Let op: `app.py` importeert ook `pandas`, dat ontbreekt in `requirements.txt`.

## Controle na wijzigingen
- Syntaxcheck: `python -m py_compile app.py sessie2.py sessie3.py mail3.py`
- Start de app en open de betreffende pagina: `streamlit run app.py`
- Controleer de YAML-bestanden die je hebt gewijzigd met `python -c "import yaml,sys; yaml.safe_load(open(sys.argv[1],encoding='utf-8'))" <bestand>`

## Stijl
- Teksten en commentaar in het Nederlands.
- Geen onnodige abstracties: de bestanden zijn zelfstandig en bewust klein.
