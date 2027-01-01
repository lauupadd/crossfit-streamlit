import altair as alt
import pandas as pd
import streamlit as st

from functions import show_flash, flash, carica_sollevamenti, elimina_sollevamento, arrotonda

show_flash()
st.header("📈 Progressi")

df = carica_sollevamenti()
if df.empty:
    st.info("Nessun sollevamento registrato: parti dalla pagina Inserimento.")
    st.stop()

# esercizi ordinati per ultimo utilizzo
ordine = df.groupby("Esercizio")["Data"].max().sort_values(ascending=False).index.tolist()
esercizio = st.selectbox("Esercizio", ordine, key="prog_esercizio")
e = df[df["Esercizio"] == esercizio].sort_values("Data")

best = e.loc[e["Massimale"].idxmax()]
ultimo = e.iloc[-1]
reale = e[e["Ripetizioni"] == 1]["Peso"].max()
c1, c2, c3 = st.columns(3)
c1.metric("Massimale teorico", f"{best['Massimale']:g} kg".replace(".", ","),
          help=f"Il migliore, del {best['Data']:%d/%m/%Y} ({best['Peso']:g} kg × {best['Ripetizioni']})")
c2.metric("Ultimo", f"{ultimo['Massimale']:g} kg".replace(".", ","),
          delta=f"{ultimo['Massimale'] - best['Massimale']:+g} kg dal record".replace(".", ",")
          if ultimo["Massimale"] < best["Massimale"] else "è il record 🏆", delta_color="off")
c3.metric("Miglior singola", f"{reale:g} kg".replace(".", ",") if pd.notna(reale) else "—",
          help="Il peso più alto sollevato con 1 ripetizione")

# ---------------------------------------------------------------- trend del massimale teorico
e = e.assign(Record=e["Massimale"].cummax(), DataTxt=e["Data"].dt.strftime("%d/%m/%Y"),
             Serie=e["Ripetizioni"].map(lambda r: f"{r} rip."))
base = alt.Chart(e).encode(x=alt.X("Data:T", title=None, axis=alt.Axis(format="%b %y")))
punti = base.mark_line(point=alt.OverlayMarkDef(size=70), color="#378ADD", strokeWidth=2).encode(
    y=alt.Y("Massimale:Q", title="kg", scale=alt.Scale(zero=False)),
    tooltip=[alt.Tooltip("DataTxt:N", title="Data"), alt.Tooltip("Peso:Q", title="Peso (kg)"),
             alt.Tooltip("Ripetizioni:Q", title="Ripetizioni"), alt.Tooltip("Massimale:Q", title="1RM teorico"),
             alt.Tooltip("Note:N")])
record = base.mark_line(interpolate="step-after", color="#f2a541", strokeDash=[5, 4]).encode(y="Record:Q")
st.altair_chart((record + punti).properties(height=300), use_container_width=True)
st.caption("Linea blu = massimale teorico di ogni sessione; linea arancione = record del momento.")

# ---------------------------------------------------------------- percentuali del massimale (per i WOD)
with st.expander("📊 Percentuali del massimale"):
    perc = list(range(50, 101, 5))
    st.dataframe(pd.DataFrame({"%": [f"{p}%" for p in perc],
                               "kg": [f"{arrotonda(best['Massimale'] * p / 100):g}".replace(".", ",") for p in perc]}),
                 hide_index=True, use_container_width=True, height=36 * (len(perc) + 1))
    st.caption("Calcolate sul massimale teorico migliore, arrotondate a 0,5 kg.")

# ---------------------------------------------------------------- tutti gli inserimenti, dal più recente
st.subheader(f"Tutti gli inserimenti ({len(e)})")
elenco = e.sort_values("Data", ascending=False)
for i, r in elenco.iterrows():
    pr = " 🏆" if r["Massimale"] == best["Massimale"] else ""
    titolo = f"{r['Data']:%d/%m/%Y} · {r['Peso']:g} kg × {r['Ripetizioni']} → {r['Massimale']:g} kg{pr}".replace(".", ",")
    with st.expander(titolo):
        st.write(f"**Note:** {r['Note'] or '—'}")
        if st.checkbox("Abilita elimina", key=f"chk_{r['_row']}"):
            if st.button("🗑️ Elimina", key=f"del_{r['_row']}"):
                if elimina_sollevamento(r):
                    flash("Inserimento eliminato.")
                else:
                    flash("⚠️ Il foglio è cambiato nel frattempo: ho ricaricato i dati, riprova.", "error")
                st.rerun()
