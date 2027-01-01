"""Protezione dell'app: serve perché su Community Cloud l'app è pubblica.

Due modi, scelti in base ai Secrets:
* se c'è la sezione [auth] -> accesso con Google (st.login) e solo le email in `allowed_emails`;
* altrimenti, se c'è `app_password` -> si entra solo con la password.
Se non c'è nessuno dei due (per esempio in locale) l'app si apre senza chiedere niente.
"""
import hmac
import streamlit as st


def _secret(nome, default=None):
    try:
        return st.secrets[nome]
    except Exception:
        return default


def _utente():
    return getattr(st, "user", None) or getattr(st, "experimental_user", None)


def richiedi_accesso():
    if _secret("auth") is not None:
        _accesso_google()
    elif _secret("app_password"):
        _accesso_password()
    elif _secret("gcp_service_account") is not None:
        # ci sono le credenziali ma nessuna protezione: meglio bloccare che lasciare l'app aperta a tutti
        st.error("L'app non è protetta: nei Secrets manca la sezione [auth] (accesso Google) o app_password. "
                 "Aggiungila in Settings → Secrets.")
        st.stop()


def _accesso_google():
    u = _utente()
    if not getattr(u, "is_logged_in", False):
        st.title("🏋️ Massimali CrossFit")
        st.button("Accedi con Google", on_click=st.login, type="primary")
        st.stop()
    consentite = [e.strip().lower() for e in _secret("allowed_emails", [])]
    email = str(getattr(u, "email", "")).lower()
    if consentite and email not in consentite:
        st.error(f"L'account {email} non è autorizzato.")
        st.button("Esci", on_click=st.logout)
        st.stop()
    st.sidebar.button("Esci", on_click=st.logout)


def _accesso_password():
    if st.session_state.get("_accesso_ok"):
        return
    st.title("🏋️ Massimali CrossFit")
    with st.form("accesso"):
        pwd = st.text_input("Password", type="password")
        entra = st.form_submit_button("Entra", type="primary")
    if entra:
        if hmac.compare_digest(pwd, str(_secret("app_password"))):
            st.session_state["_accesso_ok"] = True
            st.rerun()
        st.error("Password sbagliata.")
    st.stop()
