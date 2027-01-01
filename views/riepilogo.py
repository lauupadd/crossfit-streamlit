"""I record: la pagina da aprire per vedere a colpo d'occhio dove sei arrivata."""
from datetime import date, timedelta
import altair as alt
import pandas as pd
import streamlit as st

from functions import show_flash, carica_sollevamenti
from stile import css, hero, card, kg, ARANCIO

css()
show_flash()

df = carica_sollevamenti()
if df.empty:
    st.info("Nessun sollevamento registrato: parti dalla pagina Inserimento.")
    st.stop()

oggi = pd.Timestamp(date.today())

# ---------------------------------------------------------------- numeri in alto
pr_30 = 0
for es, g in df.groupby("Esercizio"):
    g = g.sort_values("Data")
    nuovi = g["Massimale"] > g["Massimale"].cummax().shift(fill_value=0)
    pr_30 += int((nuovi & (g["Data"] >= oggi - timedelta(days=30))).sum())
giorni = df["Data"].dt.normalize().drop_duplicates()
sett = giorni.dt.to_period("W")
serie = 0
w = oggi.to_period("W")
while w in set(sett):
    serie += 1
    w -= 1
hero("Record negli ultimi 30 giorni", f"🏆 {pr_30}",
     f"{len(giorni[giorni >= oggi - timedelta(days=30)])} giorni di allenamento · "
     + (f"{serie} settimane di fila" if serie else "allenati questa settimana per iniziare una serie"))

# ---------------------------------------------------------------- una card per esercizio (i più recenti in alto)
st.markdown("### I tuoi massimali")
cerca = st.text_input("🔎 Cerca esercizio", key="rec_cerca", label_visibility="collapsed", placeholder="🔎 Cerca esercizio")
righe = []
for es, g in df.groupby("Esercizio"):
    b = g.loc[g["Massimale"].idxmax()]
    righe.append((g["Data"].max(), es, b))
righe.sort(key=lambda x: x[0], reverse=True)
if cerca.strip():
    righe = [r for r in righe if cerca.strip().lower() in r[1].lower()]
cols = st.columns(2)
for i, (ultima, es, b) in enumerate(righe):
    giorni_fa = (oggi - ultima.normalize()).days
    quando = "oggi" if giorni_fa == 0 else ("ieri" if giorni_fa == 1 else f"{giorni_fa} giorni fa")
    with cols[i % 2]:
        card(es, b["Massimale"], f"{kg(b['Peso'])} kg × {b['Ripetizioni']} · {b['Data']:%d/%m/%y} · ultima volta {quando}",
             pr_recente=(oggi - b["Data"]).days <= 30)
        if st.button("Apri", key=f"apri_{es}", use_container_width=True):
            st.session_state["prog_esercizio"] = es
            st.switch_page("views/progressi.py")

# ---------------------------------------------------------------- calendario degli allenamenti (ultime 26 settimane)
st.markdown("### 📅 Costanza")
inizio = (oggi - timedelta(weeks=25)).to_period("W").start_time
cal = pd.DataFrame({"Data": pd.date_range(inizio, oggi, freq="D")})
conta = df.groupby(df["Data"].dt.normalize()).size()
cal["Sollevamenti"] = cal["Data"].map(conta).fillna(0).astype(int)
cal["Settimana"] = cal["Data"].dt.to_period("W").dt.start_time
cal["Giorno"] = cal["Data"].dt.dayofweek.map(lambda i: ["Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom"][i])
cal["DataTxt"] = cal["Data"].dt.strftime("%d/%m/%Y")
st.altair_chart(alt.Chart(cal).mark_rect(cornerRadius=3, stroke="#0F1115", strokeWidth=2).encode(
    x=alt.X("Settimana:O", title=None, axis=alt.Axis(labels=False, ticks=False, domain=False)),
    y=alt.Y("Giorno:N", sort=["Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom"], title=None,
            axis=alt.Axis(domain=False, ticks=False)),
    color=alt.condition("datum.Sollevamenti > 0",
                        alt.Color("Sollevamenti:Q", scale=alt.Scale(range=["#7A3A1E", ARANCIO]), legend=None),
                        alt.value("#1F242D")),
    tooltip=[alt.Tooltip("DataTxt:N", title="Giorno"), alt.Tooltip("Sollevamenti:Q")],
).properties(height=170), use_container_width=True)
st.caption("Ogni quadratino è un giorno: più è acceso, più sollevamenti hai registrato.")
