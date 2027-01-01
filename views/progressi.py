"""Il dettaglio di un esercizio: record, andamento, calcolatore percentuali + dischi, storico modificabile."""
import altair as alt
import pandas as pd
import streamlit as st

from functions import (show_flash, flash, carica_sollevamenti, elimina_sollevamento, aggiorna_sollevamento,
                       arrotonda, record_per_ripetizioni, prossimo_obiettivo, massimale_teorico)
from stile import css, hero, kg, disegna_bilanciere, ARANCIO, ORO

css()
show_flash()

df = carica_sollevamenti()
if df.empty:
    st.info("Nessun sollevamento registrato: parti dalla pagina Inserimento.")
    st.stop()

ordine = df.groupby("Esercizio")["Data"].max().sort_values(ascending=False).index.tolist()
if st.session_state.get("prog_esercizio") not in ordine:
    st.session_state["prog_esercizio"] = ordine[0]
esercizio = st.selectbox("Esercizio", ordine, key="prog_esercizio", label_visibility="collapsed")
e = df[df["Esercizio"] == esercizio].sort_values("Data")
best = e.loc[e["Massimale"].idxmax()]
ultimo = e.iloc[-1]

hero(esercizio, f"{kg(best['Massimale'])} kg",
     f"1RM teorico · {kg(best['Peso'])} kg × {best['Ripetizioni']} il {best['Data']:%d/%m/%Y} · "
     f"prossimo PR: {kg(prossimo_obiettivo(best['Massimale']))} kg")

# ---------------------------------------------------------------- record per schema di ripetizioni
rec = record_per_ripetizioni(e)
if rec:
    cols = st.columns(len(rec))
    for c, r in zip(cols, rec):
        c.metric(f"Miglior {r['Rip.']}", f"{kg(r['Peso'])} kg", help=f"{r['Data']:%d/%m/%Y}")

# ---------------------------------------------------------------- andamento
vista = st.segmented_control("Periodo", ["3 mesi", "1 anno", "Tutto"], default="Tutto", key="prog_periodo") or "Tutto"
da = {"3 mesi": pd.Timestamp.today() - pd.DateOffset(months=3),
      "1 anno": pd.Timestamp.today() - pd.DateOffset(years=1), "Tutto": e["Data"].min()}[vista]
ev = e[e["Data"] >= da].assign(Record=e["Massimale"].cummax(), DataTxt=e["Data"].dt.strftime("%d/%m/%Y"))
ev["PR"] = ev["Massimale"] >= ev["Record"]
base = alt.Chart(ev).encode(x=alt.X("Data:T", title=None, axis=alt.Axis(format="%b %y", grid=False)))
area = base.mark_area(opacity=0.18, color=ARANCIO, line=False).encode(
    y=alt.Y("Massimale:Q", title=None, scale=alt.Scale(zero=False), axis=alt.Axis(gridOpacity=0.15)))
linea = base.mark_line(color=ARANCIO, strokeWidth=3, interpolate="monotone").encode(y="Massimale:Q")
punti = base.mark_point(filled=True, size=90).encode(
    y="Massimale:Q",
    color=alt.condition("datum.PR", alt.value(ORO), alt.value(ARANCIO)),
    shape=alt.condition("datum.PR", alt.value("diamond"), alt.value("circle")),
    tooltip=[alt.Tooltip("DataTxt:N", title="Data"), alt.Tooltip("Peso:Q", title="Peso (kg)"),
             alt.Tooltip("Ripetizioni:Q", title="Rip."), alt.Tooltip("Massimale:Q", title="1RM teorico"),
             alt.Tooltip("Note:N")])
record = base.mark_line(interpolate="step-after", color=ORO, strokeDash=[4, 4], opacity=0.7).encode(y="Record:Q")
st.altair_chart((area + record + linea + punti).properties(height=260).configure_view(strokeWidth=0),
                use_container_width=True)
st.caption("Linea arancione = 1RM teorico di ogni sessione · ◆ oro = nuovo record · tratteggio = record del momento.")

# ---------------------------------------------------------------- calcolatore: percentuale -> kg -> dischi
st.markdown("### 🧮 Quanto carico?")
c1, c2 = st.columns([3, 1])
perc = c1.slider("Percentuale del massimale", 40, 110, 75, step=5, key="prog_perc", format="%d%%")
bil = c2.selectbox("Bilanciere", [15, 20, 10], format_func=lambda v: f"{v} kg", key="prog_bil")
carico = max(arrotonda(best["Massimale"] * perc / 100, 0.5), float(bil))
st.markdown(f"## {kg(carico)} kg <span style='font-size:1rem;color:#8B93A1'>({perc}% di {kg(best['Massimale'])})</span>",
            unsafe_allow_html=True)
disegna_bilanciere(carico, bil)
with st.expander("Tabella delle percentuali"):
    tab = pd.DataFrame({"%": [f"{p}%" for p in range(50, 101, 5)],
                        "kg": [kg(arrotonda(best["Massimale"] * p / 100, 0.5)) for p in range(50, 101, 5)]})
    st.dataframe(tab, hide_index=True, use_container_width=True, height=36 * (len(tab) + 1))

# ---------------------------------------------------------------- storico, dal più recente
st.markdown(f"### Storico ({len(e)})")
for _, r in e.sort_values("Data", ascending=False).iterrows():
    pr = " 🏆" if r["Massimale"] == best["Massimale"] else ""
    with st.expander(f"{r['Data']:%d/%m/%Y} · {kg(r['Peso'])} kg × {r['Ripetizioni']} → {kg(r['Massimale'])} kg{pr}"):
        if r["Note"]:
            st.write(f"📝 {r['Note']}")
        with st.form(f"mod_{r['_row']}"):
            c1, c2, c3 = st.columns(3)
            d = c1.date_input("Data", value=r["Data"].date(), format="DD/MM/YYYY")
            p = c2.number_input("Peso", min_value=0.0, step=0.5, value=float(r["Peso"]))
            n = c3.number_input("Rip.", min_value=1, max_value=30, step=1, value=int(r["Ripetizioni"]))
            t = st.text_input("Note", value=r["Note"])
            if st.form_submit_button("💾 Salva modifiche", use_container_width=True):
                ok = aggiorna_sollevamento(r, d, esercizio, p, n, t.strip())
                flash("Modificato." if ok else "⚠️ Il foglio è cambiato nel frattempo: riprova.", "success" if ok else "error")
                st.rerun()
        if st.checkbox("Abilita elimina", key=f"chk_{r['_row']}"):
            if st.button("🗑️ Elimina", key=f"del_{r['_row']}"):
                ok = elimina_sollevamento(r)
                flash("Eliminato." if ok else "⚠️ Il foglio è cambiato nel frattempo: riprova.", "success" if ok else "error")
                st.rerun()
