import streamlit as st

st.set_page_config(page_title="Massimali CrossFit", page_icon="🏋️", layout="wide")

from accesso import richiedi_accesso

richiedi_accesso()  # password o accesso Google, in base ai Secrets

inserimento = st.Page("views/inserimento.py", title="Inserimento", icon=":material/add_circle:", default=True)
progressi = st.Page("views/progressi.py", title="Progressi", icon=":material/trending_up:")
riepilogo = st.Page("views/riepilogo.py", title="Tutti i massimali", icon=":material/emoji_events:")

st.navigation([inserimento, progressi, riepilogo]).run()
