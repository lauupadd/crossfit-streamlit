from datetime import date
import streamlit as st

from functions import (show_flash, flash, carica_esercizi, carica_sollevamenti, aggiungi_sollevamento,
                       aggiungi_esercizio, massimale_teorico)

show_flash()
st.header("🏋️ Nuovo sollevamento")

esercizi = carica_esercizi()
storico = carica_sollevamenti()
NUOVO = "➕ Nuovo esercizio…"

# l'ultimo esercizio usato come scelta di partenza
ultimo = storico.sort_values("Data")["Esercizio"].iloc[-1] if not storico.empty else None
opzioni = esercizi + [NUOVO]
scelta = st.selectbox("Esercizio", opzioni, index=opzioni.index(ultimo) if ultimo in opzioni else 0)
nome_nuovo = st.text_input("Nome del nuovo esercizio") if scelta == NUOVO else ""

with st.form("nuovo", clear_on_submit=True):
    data = st.date_input("Data", value=date.today(), format="DD/MM/YYYY")
    c1, c2 = st.columns(2)
    peso = c1.number_input("Peso (kg)", min_value=0.0, step=0.5, value=None, placeholder="es. 60")
    rip = c2.number_input("Ripetizioni", min_value=1, max_value=30, step=1, value=1,
                          help="Con 1 ripetizione il massimale è il peso. Con più ripetizioni viene stimato.")
    note = st.text_input("Note", placeholder="es. cintura, sensazioni, WOD…")
    ok = st.form_submit_button("Salva", type="primary", use_container_width=True)

if ok:
    esercizio = nome_nuovo.strip() if scelta == NUOVO else scelta
    if not esercizio:
        st.error("Scrivi il nome del nuovo esercizio.")
    elif not peso:
        st.error("Inserisci il peso.")
    else:
        if scelta == NUOVO and esercizio not in esercizi:
            aggiungi_esercizio(esercizio)
        rm = massimale_teorico(peso, rip)
        prec = storico.loc[storico["Esercizio"] == esercizio, "Massimale"].max() if not storico.empty else None
        aggiungi_sollevamento(data, esercizio, peso, rip, note.strip())
        if prec is None or (rm is not None and rm > prec):
            flash(f"Nuovo record di {esercizio}: massimale teorico {rm:g} kg!".replace(".", ","), "pr")
        else:
            flash(f"Salvato: {esercizio} {peso:g} kg × {rip} → massimale teorico {rm:g} kg".replace(".", ","))
        st.rerun()

# anteprima del calcolo mentre scrivi
if peso:
    st.caption(f"Massimale teorico con questi valori: **{massimale_teorico(peso, rip):g} kg**".replace(".", ",")
               + (" (stima poco affidabile oltre le 10 ripetizioni)" if rip > 10 else ""))

# gli ultimi inserimenti di questo esercizio, per avere il riferimento sotto mano
if scelta != NUOVO and not storico.empty:
    ult = storico[storico["Esercizio"] == scelta].sort_values("Data", ascending=False).head(5)
    if not ult.empty:
        st.markdown(f"**Ultimi {scelta}**")
        vista = ult.assign(Data=ult["Data"].dt.strftime("%d/%m/%Y"))[["Data", "Peso", "Ripetizioni", "Massimale", "Note"]]
        st.dataframe(vista, hide_index=True, use_container_width=True,
                     column_config={"Peso": st.column_config.NumberColumn("Peso (kg)", format="%.1f"),
                                    "Ripetizioni": st.column_config.NumberColumn("Rip."),
                                    "Massimale": st.column_config.NumberColumn("1RM teorico", format="%.1f")})
