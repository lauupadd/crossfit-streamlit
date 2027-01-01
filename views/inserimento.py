"""Inserimento rapido, pensato per il telefono in palestra: esercizio in un tocco, peso già proposto, salva."""
from datetime import date
import streamlit as st

from functions import (show_flash, flash, carica_esercizi, carica_sollevamenti, aggiungi_sollevamento,
                       aggiungi_esercizio, massimale_teorico, prossimo_obiettivo)
from stile import css, kg

css()
show_flash()
if st.session_state.pop("_festa", False):
    st.balloons()

esercizi = carica_esercizi()
storico = carica_sollevamenti()

# ---------------------------------------------------------------- esercizio: i recenti in un tocco, gli altri nella lista
recenti = (storico.sort_values("Data", ascending=False)["Esercizio"].drop_duplicates().head(6).tolist()
           if not storico.empty else esercizi[:6])
@st.dialog("➕ Nuovo esercizio")
def nuovo_esercizio():
    nome = st.text_input("Nome", placeholder="es. Hang Power Clean")
    tipo = st.selectbox("Tipo", ["Olimpico", "Squat", "Stacco", "Spinta", "Ginnastica", "Altro"])
    if st.button("Aggiungi", type="primary", use_container_width=True):
        nome = nome.strip()
        if not nome:
            st.error("Scrivi il nome.")
        elif nome.lower() in [e.lower() for e in esercizi]:
            st.error("Questo esercizio c'è già.")
        else:
            aggiungi_esercizio(nome, tipo)
            st.session_state["_nuovo_es"] = nome   # lo seleziono al prossimo giro
            flash(f"Aggiunto {nome}: ora puoi registrare il primo sollevamento.")
            st.rerun()


c_tit, c_btn = st.columns([3, 1.3], vertical_alignment="center")
c_tit.markdown("### 🏋️ Cosa hai sollevato?")
if c_btn.button("➕ Esercizio", use_container_width=True, help="Aggiungi un esercizio alla lista"):
    nuovo_esercizio()
scelta_rapida = st.pills("Recenti", recenti, selection_mode="single", default=recenti[0] if recenti else None,
                         key="ins_recenti", label_visibility="collapsed")
altri = [e for e in esercizi if e not in recenti]
if "_nuovo_es" in st.session_state:
    st.session_state["ins_altro"] = st.session_state.pop("_nuovo_es")
if st.session_state.get("ins_altro") not in ["—"] + altri:
    st.session_state["ins_altro"] = "—"
altro = st.selectbox("Altro esercizio", ["—"] + altri, key="ins_altro",
                     help="Per gli esercizi che non sono tra i recenti")
esercizio = altro if altro != "—" else scelta_rapida

# ---------------------------------------------------------------- riferimenti dell'esercizio scelto
prec = storico[storico["Esercizio"] == esercizio] if esercizio and not storico.empty else storico.iloc[0:0]
record = prec["Massimale"].max() if not prec.empty else None
ultimo = prec.sort_values("Data").iloc[-1] if not prec.empty else None
if esercizio and record is not None:
    c1, c2, c3 = st.columns(3)
    c1.metric("Record 1RM", f"{kg(record)} kg")
    c2.metric("Ultima volta", f"{kg(ultimo['Peso'])}×{ultimo['Ripetizioni']}", help=f"{ultimo['Data']:%d/%m/%Y}")
    c3.metric("Per il PR", f"{kg(prossimo_obiettivo(record))} kg", help="Il record + 2,5 kg")

# ---------------------------------------------------------------- peso e ripetizioni (peso proposto = l'ultimo usato)
peso = st.number_input("Peso (kg)", min_value=0.0, step=0.5,
                       value=float(ultimo["Peso"]) if ultimo is not None else None, placeholder="es. 60",
                       key=f"ins_peso_{esercizio}")
rip = st.segmented_control("Ripetizioni", [1, 2, 3, 4, 5, 6, 8, 10, 12], default=1, key="ins_rip") or 1
with st.expander("Data e note"):
    data = st.date_input("Data", value=date.today(), format="DD/MM/YYYY", key="ins_data")
    note = st.text_input("Note", placeholder="es. cintura, sensazioni, WOD…", key="ins_note")

if peso:
    rm = massimale_teorico(peso, rip)
    nuovo_pr = record is None or rm > record
    st.markdown(f"Massimale teorico: **{kg(rm)} kg**" + ("  🏆 **nuovo record!**" if nuovo_pr and record is not None else "")
                + (" · stima poco affidabile oltre le 10 ripetizioni" if rip > 10 else ""))

if st.button("Salva", type="primary", use_container_width=True, disabled=not (esercizio and peso)):
    rm = massimale_teorico(peso, rip)
    aggiungi_sollevamento(data, esercizio, peso, rip, note.strip())
    if record is None or rm > record:
        flash(f"Nuovo record di {esercizio}: {kg(rm)} kg!", "pr")
        st.session_state["_festa"] = True
    else:
        flash(f"Salvato: {esercizio} {kg(peso)} kg × {rip} → {kg(rm)} kg")
    for k in ("ins_note", "ins_altro"):
        st.session_state.pop(k, None)
    st.rerun()
