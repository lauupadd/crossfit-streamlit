"""Aspetto dell'app: CSS per le card, calcolatore dei dischi, piccoli componenti HTML."""
import html
import streamlit as st

ARANCIO = "#FF6B35"
ORO = "#F5C542"

# dischi olimpici (kg -> colore, altezza in px): colori IWF
DISCHI = [(25, "#D62828", 64), (20, "#1D4ED8", 64), (15, "#EAB308", 58), (10, "#16A34A", 52),
          (5, "#F2F2F2", 44), (2.5, "#D62828", 36), (1.25, "#9CA3AF", 30), (0.5, "#9CA3AF", 24)]


def css():
    st.markdown("""
    <style>
      /* spazio in alto per non finire sotto l'header fisso (menu delle pagine + barra di Streamlit Cloud) */
      .block-container {padding-top: 5rem; padding-bottom: 3rem; max-width: 900px;}
      .card {background: linear-gradient(145deg, #1E232D, #161A21); border: 1px solid #2A303B;
             border-radius: 16px; padding: 14px 16px; margin-bottom: 10px;}
      .card .es {font-size: 0.85rem; color: #A8B0BD; text-transform: uppercase; letter-spacing: .04em;}
      .card .kg {font-size: 1.9rem; font-weight: 800; line-height: 1.15;}
      .card .kg small {font-size: 0.95rem; font-weight: 600; color: #A8B0BD;}
      .card .sub {font-size: 0.8rem; color: #8B93A1; margin-top: 2px;}
      .card.oro {border-color: #F5C54266; box-shadow: 0 0 0 1px #F5C54222 inset;}
      .hero {background: linear-gradient(135deg, #FF6B35, #F5C542); color: #111; border-radius: 18px;
             padding: 16px 18px; margin: 6px 0 14px 0;}
      .hero .t {font-size: .85rem; font-weight: 700; opacity: .75; text-transform: uppercase;}
      .hero .v {font-size: 2.3rem; font-weight: 900; line-height: 1.1;}
      .hero .s {font-size: .9rem; font-weight: 600; opacity: .8;}
      .badge {display:inline-block; padding: 2px 8px; border-radius: 999px; font-size: .72rem; font-weight: 700;
              background: #2A303B; color: #D1D5DB; margin-left: 6px;}
      .badge.pr {background: #F5C542; color: #111;}
      .bar {display:flex; align-items:center; gap:3px; margin: 10px 0 4px 0; min-height: 70px;}
      .asta {height: 10px; background: #6B7280; border-radius: 3px;}
      .disco {width: 14px; border-radius: 3px; display:flex; align-items:center; justify-content:center;}
      .legenda {font-size: .85rem; color: #C7CDD6;}
      div[data-testid="stMetricValue"] {font-weight: 800;}
      /* nasconde i pulsanti GitHub / Fork / menu che Streamlit Cloud aggiunge in alto, lasciando il menu delle pagine */
      [data-testid="stToolbarActions"], [data-testid="stAppDeployButton"], .stAppDeployButton,
      [data-testid="stMainMenu"], #MainMenu, [data-testid="stToolbar"] a[href*="github.com"],
      [data-testid="stDecoration"] {display: none !important;}
      [data-testid="stToolbar"] {right: auto !important;}
      footer, [data-testid="stStatusWidget"] {visibility: hidden;}
    </style>""", unsafe_allow_html=True)


def kg(v):
    return f"{v:g}".replace(".", ",")


def hero(titolo, valore, sotto=""):
    st.markdown(f'<div class="hero"><div class="t">{html.escape(titolo)}</div><div class="v">{valore}</div>'
                f'<div class="s">{html.escape(sotto)}</div></div>', unsafe_allow_html=True)


def card(esercizio, valore_kg, sotto, pr_recente=False):
    badge = '<span class="badge pr">🏆 PR recente</span>' if pr_recente else ""
    st.markdown(f'<div class="card{" oro" if pr_recente else ""}"><div class="es">{html.escape(esercizio)}{badge}</div>'
                f'<div class="kg">{kg(valore_kg)} <small>kg</small></div><div class="sub">{html.escape(sotto)}</div></div>',
                unsafe_allow_html=True)


def dischi_per_lato(totale, bilanciere):
    """Dischi da mettere per lato (ricerca golosa). Restituisce (lista, resto non caricabile)."""
    resto = round((totale - bilanciere) / 2, 2)
    usati = []
    if resto <= 0:
        return usati, 0.0
    for peso, _, _ in DISCHI:
        while resto >= peso - 1e-9:
            usati.append(peso)
            resto = round(resto - peso, 2)
    return usati, resto


def disegna_bilanciere(totale, bilanciere):
    usati, resto = dischi_per_lato(totale, bilanciere)
    colori = {p: (c, h) for p, c, h in DISCHI}
    dischi_html = "".join(
        f'<div class="disco" style="height:{colori[p][1]}px;background:{colori[p][0]}" title="{kg(p)} kg"></div>'
        for p in usati)
    st.markdown(f'<div class="bar"><div class="asta" style="width:70px"></div>{dischi_html}'
                f'<div class="asta" style="width:18px"></div></div>', unsafe_allow_html=True)
    if usati:
        conteggio = {}
        for p in usati:
            conteggio[p] = conteggio.get(p, 0) + 1
        testo = " + ".join(f"{n}×{kg(p)}" for p, n in conteggio.items())
        st.markdown(f'<div class="legenda">Per lato: <b>{testo}</b> kg · bilanciere {kg(bilanciere)} kg'
                    + (f" · ⚠️ restano {kg(resto * 2)} kg non caricabili" if resto > 0 else "") + "</div>",
                    unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="legenda">Solo bilanciere ({kg(bilanciere)} kg)</div>', unsafe_allow_html=True)
