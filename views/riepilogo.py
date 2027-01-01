import pandas as pd
import streamlit as st

from functions import show_flash, carica_sollevamenti

show_flash()
st.header("🏆 Tutti i massimali")

df = carica_sollevamenti()
if df.empty:
    st.info("Nessun sollevamento registrato.")
    st.stop()

righe = []
for es, g in df.groupby("Esercizio"):
    b = g.loc[g["Massimale"].idxmax()]
    u = g.loc[g["Data"].idxmax()]
    righe.append({"Esercizio": es, "1RM teorico": b["Massimale"], "Record del": b["Data"].strftime("%d/%m/%Y"),
                  "Come": f"{b['Peso']:g} kg × {b['Ripetizioni']}".replace(".", ","),
                  "Ultima volta": u["Data"].strftime("%d/%m/%Y"), "Sessioni": len(g)})
t = pd.DataFrame(righe).sort_values("Esercizio")
st.dataframe(t, hide_index=True, use_container_width=True,
             column_config={"1RM teorico": st.column_config.NumberColumn(format="%.1f kg")})
st.caption("Per ogni esercizio il massimale teorico migliore e quando l'hai fatto. I dettagli sono nella pagina Progressi.")
