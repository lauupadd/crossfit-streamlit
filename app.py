import streamlit as st

st.set_page_config(page_title="Massimali CrossFit", page_icon="🏋️", layout="centered")

from accesso import richiedi_accesso

richiedi_accesso()  # password o accesso Google, in base ai Secrets

inserimento = st.Page("views/inserimento.py", title="Inserisci", icon=":material/add_circle:", default=True)
record = st.Page("views/riepilogo.py", title="Record", icon=":material/emoji_events:")
progressi = st.Page("views/progressi.py", title="Esercizio", icon=":material/trending_up:")

# menu in alto: più comodo del menu laterale sul telefono
st.navigation([inserimento, record, progressi], position="top").run()
