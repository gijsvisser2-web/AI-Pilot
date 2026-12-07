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
    # Index alleen bij de eerste keer tonen. Daarna geldt de widgetstatus:
    # een index uit ss[k] liep 1 klik achter, waardoor wisselen niet bleef staan.
    if "w_" + k not in ss:
        ss["w_" + k] = ss[k] if ss[k] in opties else None
    ss[k] = st.radio(label, opties, index=None, key="w_" + k, horizontal=horizontal)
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
    kop("2. Wat werkte")
    tekst("Dit resultaat verwacht ik: " + ss.get("ontvang", ""))
    tekst("Wat hielp: " + (", ".join(ss.get("hielp", [])) or "-"))
    tekst("Volgende keer meteen in mijn eerste vraag: " + (ss.get("vooruit") or "-"))
    kop("3. Mijn werkwijze")
    tekst("Gemaakt: " + (ss.get("gemaakt") or "-"))
    tekst(ss.get("vastgelegd", ""), mono=True)
    kop("4. Test")
    tekst("Dit moest er zeker in staan: " + ss.get("punten", ""))
    tekst("Meteen bruikbaar: " + (ss.get("score") or "-"))
    tekst("Wat ik zelf nog aanpaste: " + (ss.get("herstel") or "niets"))
    kop("5. Mijn plan")
    tekst("Eerste keer in echt werk: " + ss.get("moment", ""))
    tekst("Hier bewaar ik mijn werkwijze: " + ss.get("bewaarplek", ""))
    if ss.get("idee_coe", "").strip():
        tekst("Idee voor het AI CoE: " + ss.get("idee_coe", ""))
    return bytes(pdf.output())


def samenvatting():
    return "\n".join(
        [
            f"Dit resultaat verwacht ik: {ss.get('ontvang', '')}",
            f"Wat hielp: {', '.join(ss.get('hielp', [])) or '-'}",
            f"Meteen bruikbaar: {ss.get('score') or '-'}",
            f"Eerste keer in echt werk: {ss.get('moment', '')}",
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
    # Op het pauzescherm staat deel 3 nog niet open: toon "Pauze" en de voortgang van deel 2.
    pauze = ss.stap == 3 and not ss.get("code2")
    st.progress((ss.stap - 1 if pauze else ss.stap) / LAATSTE)
    st.caption("Pauze" if pauze else f"Deel {ss.stap} van {LAATSTE}")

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
    st.error(s["grens_tekst"], icon="⛔")
    navigatie(bool(start) and bool(idee), "Kies waar je mee verdergaat en vul je idee in.")

elif ss.stap == 2:
    s = D["vraag"]
    st.title(s["titel"])
    tijd(s["tijd"])
    st.write(s["intro"])
    # De meetlat staat direct voor stap 1: daar vraag je erom, in stap 2 toets je eraan.
    st.markdown(f"#### {s['ontvang_kop']}")
    st.write(s["ontvang_tekst"])
    ontvang = bewaar_tekst(s["ontvang_label"], "ontvang", area=True, placeholder=s.get("ontvang_voorbeeld", ""))
    met_agent = ss.get("start") == D["verder"]["start_opties"][1]
    st.markdown(f"#### {s['a_titel']}")
    st.write(s["a_tekst_agent"] if met_agent else s["a_tekst"])
    st.caption("🔒 " + s["data"])
    with st.expander("➕ " + s["verzonnen_titel"]):
        st.write(s["verzonnen_tekst"])
        prompt(s["verzonnen_prompt"], "Testbestand met verzonnen rijen")
    st.markdown(f"#### {s['b_titel']}")
    st.write(s["b_tekst"])
    lijst(s["b_vragen"])
    st.markdown(f"#### {s['c_titel']}")
    st.write(s["c_tekst"])
    if met_agent:
        st.caption(s["c_tekst_agent"])
    for z in s["zetten"]:
        st.markdown(f"**{z['label']}**  \n:gray[{z['voorbeeld']}]")
    # Het Excel-blok hoort bij de laatste manier: Vraag naar de beste weg.
    with st.expander("➕ " + s["verder_titel"]):
        st.write(s["verder_tekst"])
        prompt(s["verder_prompt"])
        st.caption(s["verder_tip"])
    st.divider()
    st.markdown(f"#### {s['werkte_titel']}")
    st.write(s["werkte_tekst"])
    ss.setdefault("hielp", [])
    ss["hielp"] = st.multiselect(s["hielp_label"], s["hielp_opties"], default=ss["hielp"], key="w_hielp", placeholder="Kies 1 of meer")
    vooruit = bewaar_tekst(s["vooruit_label"], "vooruit", placeholder=s.get("vooruit_voorbeeld", ""))
    # {verschil} gaat naar de agentprompt in deel 3: die chat heeft het agentgesprek niet gezien.
    ss["verschil"] = ", ".join(ss["hielp"]).lower() + (f". Volgende keer meteen: {vooruit.strip()}" if vooruit.strip() else "")
    navigatie(bool(ontvang) and bool(ss["hielp"]), "Schrijf op welk resultaat je verwacht en vink aan wat je deed.")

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
        st.markdown("**Lees het**")
        st.write(s["agent_check"])
        st.caption(s["agent_zonder"])
    vastgelegd = ""
    if r:
        label = s["resultaat_label_inrichten"] if r == "inrichten" else s["resultaat_label"]
        vastgelegd = bewaar_tekst(label, "vastgelegd", area=True)
        if r == "tekst":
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
    st.markdown(f"#### {s['punten_titel']}")
    if (ss.get("ontvang") or "").strip():
        st.info(f"{s['punten_terug']} {ss['ontvang'].strip()}")
    punten = bewaar_tekst(s["punten_label"], "punten", area=True, placeholder=s.get("punten_voorbeeld", ""))
    r = route() or "tekst"
    st.write(s["test_" + {"tekst": "instructie", "inrichten": "inrichten", "agent": "agent"}[r]])
    if r == "tekst" and ss.get("vastgelegd", "").strip():
        prompt(ss["vastgelegd"].strip(), "Jouw instructie", "een tijdelijke chat in Copilot")
    score = bewaar_keuze(s["score_vraag"], s["scores"], "score")
    meteen = score == s["scores"][0]
    herstel = ""
    if score and not meteen:
        st.info(s["bijna"] if score == s["scores"][1] else s["niet_goed"])
        herstel = bewaar_tekst(s["herstel_label"], "herstel", area=True)
    elif meteen:
        ss["herstel"] = ""
    st.caption("🔒 " + s["klantregel"])
    if r != "inrichten":
        with st.expander("➕ " + s["verder_titel"]):
            st.write(s["verder_tekst"])
            prompt(vul_in(s["verder_prompt"], resultaat=ss.get("vastgelegd", "")))
    navigatie(bool(punten) and bool(score) and (meteen or bool(herstel)), "Schrijf je 3 punten op, kies of je de uitkomst meteen kunt gebruiken, en zo niet: wat je zelf nog aanpaste.")

elif ss.stap == 5:
    s = D["bewaar"]
    st.title(s["titel"])
    tijd(s["tijd"])
    st.write(s["intro"])
    st.subheader(s["moment_kop"])
    moment = bewaar_tekst(s["moment_label"], "moment", placeholder=s.get("moment_voorbeeld", ""))
    st.caption(s["moment_hulp"])
    st.subheader("Bewaar je werkwijze")
    st.write(s["bewaar_tekst"][route() or "tekst"] + " " + s["bewaar_pdf"])
    plek = bewaar_tekst(s["bewaar_label"], "bewaarplek")
    st.subheader("Veiligheidscheck")
    st.markdown(f"**{s['veilig_intro']}**")
    veilig = [bewaar_vinkje(regel, f"veilig{i}") for i, regel in enumerate(s["veilig"])]
    st.caption(s["twijfel"])
    st.subheader(s["idee_kop"])
    st.write(s["idee_tekst"])
    bewaar_tekst(s["idee_label"], "idee_coe", area=True, placeholder=s.get("idee_voorbeeld", ""))
    st.caption(f"💡 {s['waarom']}")
    if all(veilig) and moment and plek:
        st.markdown("**Deel in Teams**")
        st.caption("Kopieer de grijze zin en plak hem in de draad in het Teams-kanaal.")
        st.code(
            vul_in(s["teams"], ontvang=ss.get("ontvang", ""), score=(ss.get("score") or "").lower(), herstel=ss.get("herstel") or "niets"),
            language=None,
            wrap_lines=True,
        )
        st.download_button("⬇ Download alles als pdf", data=maak_pdf(), file_name=pdf_naam(), mime="application/pdf", type="primary")
        with st.expander("Of kopieer een korte samenvatting"):
            st.code(samenvatting(), language=None, wrap_lines=True)
        st.success(s["afsluiting"])
    else:
        st.caption("Vul je eerste moment en je bewaarplek in en zet de 3 vinkjes van de veiligheidscheck. Dan verschijnt de pdf.")
    navigatie()
