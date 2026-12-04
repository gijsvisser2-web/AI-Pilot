"""Sessie 2 AI-pilot: bouw je werkwijze.

Alle teksten en prompts staan in sessie2_basis.yaml, onder "delen". Per afdeling legt
sessie2_<afdeling>.yaml daar alleen de verschillen overheen, vooral voorbeelden. Kies de afdeling
met ?pilot=<naam> achter de link, bijvoorbeeld ?pilot=hr. Zonder ?pilot= laadt de app cc.
De app slaat niets op. Invoer blijft alleen in de sessie van de deelnemer.

Opbouw: 5 delen. Elk deel heeft een basisopdracht en een blok "Verder?" voor wie meer wil.
Deel 3 en 4 volgen de keuze "Wat heb je gemaakt?": een tekst (instructie), een ingericht bestand
(handleiding) of een betere agent.
"""
import re
from datetime import date, datetime
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
import yaml
from fpdf import FPDF

MAP = Path(__file__).parent
TRAINER_STANDAARD = "Gijs"
STANDAARD_PILOT = "cc"  # zonder ?pilot= in de link


# ---------- inhoud laden ----------
def kies_bestand():
    """sessie2_<pilot>.yaml als ?pilot=<pilot> in de link staat en het bestand bestaat, anders sessie2_cc.yaml.
    Bestaat het afdelingsbestand niet, dan alleen de basis."""
    try:
        pilot = str(st.query_params.get("pilot", ""))
    except Exception:
        pilot = ""
    pilot = re.sub(r"[^a-z0-9_]", "", pilot.lower()) or STANDAARD_PILOT
    bestand = MAP / f"sessie2_{pilot}.yaml"
    return bestand if pilot != "basis" and bestand.exists() else None


def leg_over(basis, afdeling):
    """Legt het afdelingsbestand over de basis. Blokken worden samengevoegd, losse teksten en lijsten vervangen."""
    uit = dict(basis)
    for k, w in (afdeling or {}).items():
        uit[k] = leg_over(basis[k], w) if isinstance(w, dict) and isinstance(basis.get(k), dict) and w else w
    return uit


def vervang(waarde, naam, tekst):
    """Vult {naam} overal in de inhoud in."""
    if isinstance(waarde, str):
        return waarde.replace("{" + naam + "}", tekst)
    if isinstance(waarde, list):
        return [vervang(w, naam, tekst) for w in waarde]
    if isinstance(waarde, dict):
        return {k: vervang(w, naam, tekst) for k, w in waarde.items()}
    return waarde


C = yaml.safe_load((MAP / "sessie2_basis.yaml").read_text(encoding="utf-8"))
if kies_bestand():
    C = leg_over(C, yaml.safe_load(kies_bestand().read_text(encoding="utf-8")))
TRAINER = (C.get("trainer") or "").strip() or TRAINER_STANDAARD
C = vervang(C, "trainer", TRAINER)
C = vervang(C, "gegevens", (C.get("gegevens") or "").strip() or "persoonsgegevens of klantgegevens")
CODES = C.get("codewoorden") or {}  # leeg: geen codewoorden, deelnemers gaan zelf verder
D = C["delen"]

STAPPEN = [
    "Start",
    "1. " + D["verder"]["titel"],
    "2. " + D["vraag"]["titel"],
    "3. " + D["vastleggen"]["titel"],
    "4. Test",
    "5. " + D["bewaar"]["titel"],
]
LAATSTE = len(STAPPEN) - 1
SLOT_VANAF = 3  # na deel 2 is er pauze; deel 3 gaat open na de pauze

st.set_page_config(page_title=C["titel"], page_icon="🛠", layout="centered")
ss = st.session_state
ss.setdefault("stap", 0)
ss.setdefault("code1", False)
ss.setdefault("code2", not D.get("wacht"))  # geen wacht in de yaml: geen pauzepagina


def script(html):
    """Voert een stukje JavaScript uit. Nieuwe Streamlit: st.iframe. Oude Streamlit: components.html."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=1)
    else:
        components.html(html, height=0)


# ---------- hulpfuncties ----------
def bewaar_tekst(label, k, area=False, **kw):
    ss.setdefault(k, kw.pop("standaard", ""))
    if area:
        kw.setdefault("height", "content")
    veld = st.text_area if area else st.text_input
    ss[k] = veld(label, value=ss[k], key="w_" + k, **kw)
    return ss[k].strip()


def bewaar_vinkje(label, k):
    ss.setdefault(k, False)
    ss[k] = st.checkbox(label, value=ss[k], key="w_" + k)
    return ss[k]


def bewaar_keuze(label, opties, k, horizontal=False):
    ss.setdefault(k, None)
    index = opties.index(ss[k]) if ss[k] in opties else None
    ss[k] = st.radio(label, opties, index=index, key="w_" + k, horizontal=horizontal)
    return ss[k]


def vul_in(tekst, **waarden):
    waarden.setdefault("functie", ss.get("functie", ""))
    waarden.setdefault("afdeling", ss.get("afdeling", ""))
    for naam, waarde in waarden.items():
        waarde = (waarde or "").strip() or f"[{naam}]"
        # Volgt er in het sjabloon al een punt? Dan geen tweede punt.
        tekst = tekst.replace("{" + naam + "}.", waarde.rstrip(". ") + ".")
        tekst = tekst.replace("{" + naam + "}", waarde)
    return tekst


def tijd(minuten):
    st.caption(f"⏱ {minuten} minuten")


KOPIEER_UITLEG = "Ga met je muis over het grijze vak. Klik rechtsboven op het kopieericoon."


def prompt(tekst, label="Prompt voor Copilot", plak="Copilot Chat"):
    with st.container(border=True):
        st.markdown(f"📋 **{label}**  \n:gray[{KOPIEER_UITLEG} Plak in {plak}.]")
        st.code(tekst, language=None, wrap_lines=True)


def lijst(regels):
    st.markdown("\n".join(f"- {r}" for r in regels))


def navigatie(mag_door=True, reden=""):
    # Terug werkt net als Volgende pas na het tekenen van de velden.
    # Zo blijft invoer bewaard als iemand typt en direct op Terug klikt.
    links, rechts, _ = st.columns([1, 1, 3])
    if ss.stap > 1:
        if links.button("Terug", key=f"terug_{ss.stap}", use_container_width=True):
            ss.stap -= 1
            st.rerun()
    if ss.stap < LAATSTE:
        if rechts.button("Volgende", key=f"volgende_{ss.stap}", type="primary", use_container_width=True):
            if mag_door:
                ss.stap += 1
                st.rerun()
            else:
                st.error(reden or "Je bent nog niet klaar met dit deel.")


def codewoord_ok(invoer, juist):
    return invoer.strip().upper().replace(" ", "") == juist.strip().upper().replace(" ", "")


def route():
    """Wat de deelnemer in deel 2 maakte: 'tekst', 'inrichten' of 'agent'."""
    opties = D["vastleggen"]["gemaakt_opties"]
    keuze = ss.get("gemaakt")
    if keuze not in opties:
        return None
    return ["tekst", "inrichten", "agent"][opties.index(keuze)]


# ---------- pdf ----------
VERVANG = {
    "’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-", "…": "...", "•": "-",
    "→": "->", "≥": ">=", "≤": "<=", "€": "EUR ", "✓": "v", "✔": "v", "✅": "v", "❌": "x",
}


def latin(t):
    for a, b in VERVANG.items():
        t = t.replace(a, b)
    # Wat dan nog niet in latin-1 past (zoals emoji), valt weg in plaats van een '?' te worden.
    return t.encode("latin-1", "ignore").decode("latin-1")


def als_dan():
    """'Als ..., dan ...' zonder dubbel 'als' of 'dan' als de deelnemer die woorden zelf al typte."""
    def zonder(tekst, woord):
        return re.sub(rf"^\s*{woord}\b[\s,]*", "", tekst or "", flags=re.IGNORECASE).strip().rstrip(".")
    return f"Als {zonder(ss.get('als', ''), 'als')}, dan {zonder(ss.get('dan', ''), 'dan')}."


def pdf_naam():
    """Unieke naam, zodat niemand in de Teams-map de pdf van een ander overschrijft."""
    def slug(x):
        return re.sub(r"[^a-z0-9]+", "-", (x or "").lower()).strip("-")
    delen = ["werkwijze", slug(C["pilot"].replace("AI-pilot", "")), slug(ss.get("functie", ""))[:30], f"{datetime.now():%Y%m%d-%H%M%S}"]
    return "-".join(d for d in delen if d) + ".pdf"


def maak_pdf():
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(True, margin=15)
    pdf.add_page()
    w = pdf.w - pdf.l_margin - pdf.r_margin

    def kop(t, grootte=13):
        pdf.ln(3)
        pdf.set_font("Helvetica", "B", grootte)
        pdf.set_text_color(31, 42, 107)
        pdf.multi_cell(w, 7, latin(t), new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(27, 31, 59)

    def tekst(t, mono=False):
        pdf.set_font("Courier" if mono else "Helvetica", "", 8 if mono else 11)
        pdf.multi_cell(w, 4.5 if mono else 6, latin(t or "-"), align="L", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(240, 110, 30)
    pdf.cell(w, 10, latin(f"{C['pilot']}: {C['titel']}"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(90, 90, 90)
    pdf.cell(w, 6, latin(f"{C['sessie']}, {date.today():%d-%m-%Y}"), new_x="LMARGIN", new_y="NEXT")

    kop("1. Waar ik mee verderga")
    tekst("Functie: " + ss.get("functie", "") + ", afdeling: " + ss.get("afdeling", ""))
    tekst("Idee: " + ss.get("idee", ""))
    tekst("Soort: " + (ss.get("soort") or "-"))
    tekst("Wat ik wil ontvangen: " + ss.get("ontvang", ""))
    tekst("Wat Copilot doet: " + (ss.get("rol") or "-"))
    kop("2. De vraag die werkte")
    tekst(ss.get("vraag_ok", ""), mono=True)
    tekst("Wat het verschil maakte: " + ss.get("verschil", ""))
    kop("3. Mijn werkwijze")
    tekst("Gemaakt: " + (ss.get("gemaakt") or "-"))
    tekst(ss.get("vastgelegd", ""), mono=True)
    kop("4. Test")
    tekst("Dit moest er zeker in staan: " + ss.get("punten", ""))
    tekst("Score: " + (ss.get("score") or "-"))
    tekst("Wat ik zelf nog moest doen: " + ss.get("herstel", ""))
    kop("5. Mijn plan")
    tekst(als_dan())
    tekst("Hier bewaar ik mijn werkwijze: " + ss.get("bewaarplek", ""))
    for i in range(1, len(D["bewaar"]["tests"]) + 1):
        tekst(f"Test {i}: " + ss.get(f"plan{i}", ""))
    if ss.get("idee_coe", "").strip():
        tekst("Idee voor het AI CoE: " + ss.get("idee_coe", ""))
    return bytes(pdf.output())


def samenvatting():
    tests = "; ".join(ss.get(f"plan{i}", "") for i in range(1, len(D["bewaar"]["tests"]) + 1))
    return "\n".join(
        [
            f"Wat ik wil ontvangen: {ss.get('ontvang', '')}",
            f"Wat het verschil maakte: {ss.get('verschil', '')}",
            f"Test: {ss.get('score') or '-'}",
            als_dan(),
            f"Testmomenten: {tests}",
            f"Mijn werkwijze: {ss.get('vastgelegd', '')}",
        ]
    )


# ---------- zijbalk ----------
with st.sidebar:
    st.markdown(f"**{C['pilot']}**  \n{C['sessie']}")
    for i, naam in enumerate(STAPPEN):
        if i < ss.stap:
            st.markdown(f":green[✓ {naam}]")
        elif i == ss.stap:
            st.markdown(f":orange[**● {naam}**]")
        elif (i >= 1 and not ss.code1) or (i >= SLOT_VANAF and not ss.code2):
            st.markdown(f":gray[🔒 {naam}]")
        else:
            st.markdown(f"○ {naam}")
    st.divider()
    for w in C["zijbalk_waarschuwingen"]:
        st.markdown(f":red[{w}]")

# Bij een nieuw deel naar boven scrollen
if ss.get("_vorige_stap") != ss.stap:
    ss["_vorige_stap"] = ss.stap
    script(
        "<script>/*" + str(ss.stap) + "*/ const d = window.parent.document;"
        " for (const s of ['[data-testid=\"stMain\"]', 'section.main', '[data-testid=\"stAppViewContainer\"]'])"
        " { const e = d.querySelector(s); if (e) e.scrollTo(0, 0); } window.parent.scrollTo(0, 0);</script>"
    )

# Waarschuwing van de browser bij verversen of sluiten, zodra iemand begonnen is.
if ss.stap > 0:
    script(
        "<script>for (const w of [window.parent, window.top]) { try { if (!w.__aiPilotWacht) {"
        " w.__aiPilotWacht = true; w.addEventListener('beforeunload', function (e) {"
        " e.preventDefault(); e.returnValue = ''; }); } } catch (err) {} }</script>"
    )
    st.progress(ss.stap / LAATSTE)
    st.caption(f"Deel {ss.stap} van {LAATSTE}")

# ---------- delen ----------
if ss.stap == 0:
    s = C["start"]
    st.title(C["titel"])
    st.write(s["tekst"])
    st.info(s["zo_werk_je"])
    st.caption(s["functie_hulp"])
    functie = bewaar_tekst(s["functie_label"], "functie")
    afdeling = bewaar_tekst(s["afdeling_label"], "afdeling", standaard=s.get("afdeling_standaard", ""))
    code = st.text_input(f"Codewoord van {TRAINER}", key="w_code1") if CODES.get("start") else ""
    if st.button("Start", type="primary"):
        if not functie or not afdeling:
            st.error("Vul eerst je functie en je afdeling in.")
        elif not CODES.get("start") or codewoord_ok(code, CODES["start"]):
            ss.code1 = True
            ss.stap = 1
            st.rerun()
        else:
            st.error(f"Dit codewoord klopt niet. Vraag het aan {TRAINER}.")

elif ss.stap == 1:
    s = D["verder"]
    st.title(s["titel"])
    tijd(s["tijd"])
    st.write(s["intro"])
    start = bewaar_keuze(s["start_vraag"], s["start_opties"], "start")
    if start == s["start_opties"][1]:
        st.caption(s["agent_tekst"])
    with st.expander("🔎 " + s["hulp_titel"], expanded=start == s["start_opties"][2]):
        if start == s["start_opties"][2]:
            st.write(s["weet_niet_tekst"])
        st.write(s["hulp_tekst"])
        prompt(vul_in(s["hulp_prompt"]))
    idee = bewaar_tekst(s["idee_label"], "idee", area=True, placeholder=s.get("idee_voorbeeld", ""))
    soort = bewaar_keuze(s["soort_vraag"], s["soorten"], "soort")
    ontvang = bewaar_tekst(s["ontvang_label"], "ontvang", area=True, placeholder=s.get("ontvang_voorbeeld", ""))
    rol = bewaar_keuze(s["rol_vraag"], s["rollen"], "rol")
    st.caption(s["rollen_hulp"])
    helpt_niet = rol == s["rollen"][-1]
    if helpt_niet:
        st.warning(s["niet_tekst"])
    navigatie(
        bool(start) and bool(idee) and bool(soort) and bool(ontvang) and bool(rol) and not helpt_niet,
        s["niet_tekst"] if helpt_niet else "Vul je idee in, kies wat je wilt ontvangen en wat Copilot doet.",
    )

elif ss.stap == 2:
    s = D["vraag"]
    st.title(s["titel"])
    tijd(s["tijd"])
    st.write(s["intro"])
    if (ss.get("ontvang") or "").strip():
        st.info(f"**{s['ontvang_kop']}** {ss['ontvang'].strip()}")
    met_agent = ss.get("start") == D["verder"]["start_opties"][1]
    st.markdown(f"#### {s['a_titel']}")
    st.write(s["a_tekst_agent"] if met_agent else s["a_tekst"])
    st.caption("🔒 " + s["data"])
    st.markdown(f"#### {s['b_titel']}")
    lijst(s["b_vragen"])
    st.markdown(f"#### {s['c_titel']}")
    st.write(s["c_tekst"])
    if met_agent:
        st.caption(s["c_tekst_agent"])
    for z in s["zetten"]:
        st.markdown(f"**{z['label']}**  \n:gray[{z['voorbeeld']}]")
    st.markdown(f"#### {s['d_titel']}")
    st.write(s["d_tekst"])
    st.divider()
    vraag_ok = bewaar_tekst(s["vraag_label"], "vraag_ok", area=True)
    verschil = bewaar_tekst(s["verschil_label"], "verschil", placeholder=s.get("verschil_voorbeeld", ""))
    with st.expander("➕ " + s["verder_titel"]):
        st.write(s["verder_tekst"])
        prompt(s["verder_prompt"])
        st.caption(s["verder_tip"])
        st.write(s["verzonnen_tekst"])
        prompt(s["verzonnen_prompt"], "Testbestand met verzonnen rijen")
    navigatie(bool(vraag_ok) and bool(verschil), "Plak de vraag die het beste werkte en schrijf op wat het verschil maakte.")

elif ss.stap == 3 and not ss.code2:
    s = D["wacht"]
    st.markdown("# ⏸")
    st.title(s["titel"])
    st.write(s["tekst"])
    st.info(s["tip"])
    code = st.text_input("Codewoord", key="w_code2") if CODES.get("verder") else ""
    links, rechts, _ = st.columns([1, 1, 3])
    links.button("Terug", key="terug_wacht", on_click=lambda: ss.update(stap=2), use_container_width=True)
    if rechts.button("Verder", type="primary", use_container_width=True):
        if not CODES.get("verder") or codewoord_ok(code, CODES["verder"]):
            ss.code2 = True
            st.rerun()
        else:
            st.error(f"Dit codewoord klopt niet. Wacht op {TRAINER}.")

elif ss.stap == 3:
    s = D["vastleggen"]
    st.title(s["titel"])
    tijd(s["tijd"])
    st.write(s["intro"])
    bewaar_keuze(s["gemaakt_vraag"], s["gemaakt_opties"], "gemaakt")
    r = route()
    if r == "tekst":
        st.write(s["instructie_tekst"])
        prompt(s["instructie_prompt"])
        st.markdown("**Lees het**")
        lijst(s["instructie_check"])
        st.caption(s["instructie_regel"])
    elif r == "inrichten":
        st.write(s["inrichten_tekst"])
        prompt(s["inrichten_prompt"])
        with st.expander("✅ " + s["inrichten_check_titel"]):
            lijst(s["inrichten_check"])
    elif r == "agent":
        st.write(s["agent_tekst"])
        prompt(vul_in(s["agent_prompt"], verschil=ss.get("verschil", "")))
    vastgelegd = ""
    if r:
        vastgelegd = bewaar_tekst(s["resultaat_label"], "vastgelegd", area=True)
        if r != "inrichten":
            with st.expander("➕ " + s["verder_titel"]):
                st.write(s["verder_tekst"])
                st.markdown("\n".join(f"{i}. {x}" for i, x in enumerate(s["agent_stappen"], 1)))
                st.caption(s["agent_noot"])
    navigatie(bool(r) and bool(vastgelegd), "Kies wat je hebt gemaakt en plak wat Copilot schreef.")

elif ss.stap == 4:
    s = D["test"]
    st.title(s["titel"])
    tijd(s["tijd"])
    st.write(s["intro"])
    punten = bewaar_tekst(s["punten_label"], "punten", area=True, placeholder=s.get("punten_voorbeeld", ""))
    r = route() or "tekst"
    st.write(s["test_" + {"tekst": "instructie", "inrichten": "inrichten", "agent": "agent"}[r]])
    if r == "tekst" and ss.get("vastgelegd", "").strip():
        prompt(ss["vastgelegd"].strip(), "Jouw instructie", "een tijdelijke chat in Copilot")
    st.markdown(f"**{s['controle_intro']}**")
    for i, regel in enumerate(s["controle"]):
        bewaar_vinkje(regel, f"c4_{i}")
    score = bewaar_keuze("Mijn score", s["scores"], "score", horizontal=True)
    herstel = bewaar_tekst(s["herstel_label"], "herstel", area=True)
    if score and score != s["scores"][0]:
        st.info(s["niet_goed"])
    st.caption("🔒 " + s["klantregel"])
    if r != "inrichten":
        with st.expander("➕ " + s["verder_titel"]):
            st.write(s["verder_tekst"])
            prompt(vul_in(s["verder_prompt"], resultaat=ss.get("vastgelegd", "")))
    navigatie(bool(punten) and bool(score) and bool(herstel), "Schrijf op wat er zeker in moet staan, kies een score en vul in wat je zelf nog moest doen.")

elif ss.stap == 5:
    s = D["bewaar"]
    st.title(s["titel"])
    tijd(s["tijd"])
    st.write(s["intro"])
    st.subheader("Jouw als-dan-plan")
    st.write(s["plan_intro"])
    als = bewaar_tekst(s["als_label"], "als")
    dan = bewaar_tekst(s["dan_label"], "dan")
    st.caption(s["tests_hulp"])
    for i, regel in enumerate(s["tests"], 1):
        bewaar_tekst(regel, f"plan{i}")
    st.subheader("Bewaar je werkwijze")
    st.write(s["bewaar_tekst"])
    plek = bewaar_tekst(s["bewaar_label"], "bewaarplek")
    st.subheader("Veiligheidscheck")
    st.markdown(f"**{s['veilig_intro']}**")
    veilig = [bewaar_vinkje(regel, f"veilig{i}") for i, regel in enumerate(s["veilig"])]
    st.caption(s["twijfel"])
    bewaar_tekst(s["idee_label"], "idee_coe", area=True)
    st.caption(f"💡 {s['waarom']}")
    if all(veilig) and als and dan and plek:
        st.markdown("**Deel in Teams**")
        st.caption("Kopieer de grijze zin en plak hem in de draad in het Teams-kanaal.")
        st.code(
            vul_in(s["teams"], ontvang=ss.get("ontvang", ""), score=(ss.get("score") or "").lower(), herstel=ss.get("herstel", "")),
            language=None,
            wrap_lines=True,
        )
        st.download_button("⬇ Download alles als pdf", data=maak_pdf(), file_name=pdf_naam(), mime="application/pdf", type="primary")
        with st.expander("Of kopieer een korte samenvatting"):
            st.code(samenvatting(), language=None, wrap_lines=True)
        st.success(s["afsluiting"])
    else:
        st.caption("Vul je als-dan-plan en je bewaarplek in en zet de 3 vinkjes van de veiligheidscheck. Dan verschijnt de pdf.")
    navigatie()
