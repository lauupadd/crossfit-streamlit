"""Accesso al foglio Google e calcoli dell'app dei massimali."""
import os
from datetime import datetime, timedelta

import gspread
import pandas as pd
import streamlit as st

SOLLEVAMENTI = "Sollevamenti"   # Data | Esercizio | Peso | Ripetizioni | Note
ESERCIZI = "Esercizi"           # Esercizio | Tipo
CACHE_TTL = 300


# ---------------------------------------------------------------- massimale teorico
def massimale_teorico(peso, ripetizioni):
    """Massimale teorico (1RM) con la formula di Epley: peso × (1 + ripetizioni / 30).
    Con 1 ripetizione il massimale è il peso stesso. Oltre le 10 ripetizioni la stima diventa poco affidabile."""
    try:
        peso, rip = float(peso), int(ripetizioni)
    except (TypeError, ValueError):
        return None
    if peso <= 0 or rip <= 0:
        return None
    return round(peso if rip == 1 else peso * (1 + rip / 30), 1)


def arrotonda(kg, passo=0.5):
    return round(kg / passo) * passo


# ---------------------------------------------------------------- messaggi dopo il rerun
def flash(msg, kind="success"):
    st.session_state.setdefault("_flash", []).append((kind, msg))


def show_flash():
    for kind, msg in st.session_state.pop("_flash", []):
        if kind == "error":
            st.error(msg)
        else:
            st.toast(msg, icon="🏆" if kind == "pr" else "✅")


# ---------------------------------------------------------------- connessione
def _credenziali():
    try:
        if "gcp_service_account" in st.secrets:
            return dict(st.secrets["gcp_service_account"])
    except Exception:
        pass
    return None


def _sheet_id():
    try:
        return st.secrets["sheet_id"]
    except Exception:
        st.error("Manca `sheet_id` nei secrets: vedi il README.")
        st.stop()


@st.cache_resource
def get_gsheet():
    info = _credenziali()
    if info is None and not os.path.exists("service_account.json"):
        st.error("Mancano le credenziali: nei Secrets dell'app (Settings → Secrets) non c'è la sezione "
                 "[gcp_service_account]. Incolla lì tutto il contenuto di .streamlit/secrets.toml e salva.")
        st.stop()
    gc = gspread.service_account_from_dict(info) if info else gspread.service_account(filename="service_account.json")
    return gc.open_by_key(_sheet_id())


def invalidate_cache():
    st.cache_data.clear()


def _data(v):
    """Data dal foglio: numero seriale (data vera) o testo ISO / gg/mm/aaaa."""
    if isinstance(v, bool) or v in (None, ""):
        return pd.NaT
    if isinstance(v, (int, float)):
        return datetime(1899, 12, 30) + timedelta(days=float(v))
    p = pd.to_datetime(str(v).strip(), format="%Y-%m-%d", errors="coerce")
    return p if pd.notna(p) else pd.to_datetime(str(v).strip(), dayfirst=True, errors="coerce")


def _num(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    try:
        return float(str(v).strip().replace(",", "."))
    except ValueError:
        return None


# ---------------------------------------------------------------- letture
@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def carica_sollevamenti():
    ws = get_gsheet().worksheet(SOLLEVAMENTI)
    recs = ws.get_all_records(value_render_option="UNFORMATTED_VALUE")
    cols = ["Data", "Esercizio", "Peso", "Ripetizioni", "Note"]
    if not recs:
        return pd.DataFrame(columns=cols + ["_row", "Massimale"])
    df = pd.DataFrame(recs)
    df["_row"] = range(2, len(df) + 2)           # riga del foglio, prima di qualsiasi filtro
    for c in cols:
        if c not in df.columns:
            df[c] = ""
    df["Data"] = df["Data"].apply(_data)
    df["Peso"] = df["Peso"].apply(_num)
    df["Ripetizioni"] = pd.to_numeric(df["Ripetizioni"], errors="coerce").fillna(1).astype(int)
    df["Esercizio"] = df["Esercizio"].astype(str).str.strip()
    df["Note"] = df["Note"].fillna("").astype(str)
    df = df[df["Data"].notna() & df["Peso"].notna() & (df["Esercizio"] != "")]
    df["Massimale"] = [massimale_teorico(p, r) for p, r in zip(df["Peso"], df["Ripetizioni"])]
    return df


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def carica_esercizi():
    ws = get_gsheet().worksheet(ESERCIZI)
    recs = ws.get_all_records()
    nomi = [str(r.get("Esercizio", "")).strip() for r in recs]
    return sorted({n for n in nomi if n})


# ---------------------------------------------------------------- scritture
def aggiungi_sollevamento(data, esercizio, peso, ripetizioni, note):
    get_gsheet().worksheet(SOLLEVAMENTI).append_row(
        [data.isoformat(), esercizio, float(peso), int(ripetizioni), note], value_input_option="USER_ENTERED")
    invalidate_cache()


def aggiungi_esercizio(nome, tipo=""):
    get_gsheet().worksheet(ESERCIZI).append_row([nome, tipo], value_input_option="USER_ENTERED")
    invalidate_cache()


def _riga_corrisponde(valori, r):
    valori = list(valori) + [""] * 5
    d = _data(valori[0])
    return (pd.notna(d) and d.date() == pd.Timestamp(r["Data"]).date()
            and str(valori[1]).strip() == r["Esercizio"]
            and _num(valori[2]) is not None and abs(_num(valori[2]) - float(r["Peso"])) < 0.001)


def elimina_sollevamento(r):
    """Elimina la riga solo se nel foglio c'è ancora quel sollevamento (altrimenti non tocca niente)."""
    ws = get_gsheet().worksheet(SOLLEVAMENTI)
    try:
        valori = ws.row_values(int(r["_row"]), value_render_option="UNFORMATTED_VALUE")
    except Exception:
        valori = []
    if not _riga_corrisponde(valori, r):
        invalidate_cache()
        return False
    ws.delete_rows(int(r["_row"]))
    invalidate_cache()
    return True


def aggiorna_sollevamento(r, data, esercizio, peso, ripetizioni, note):
    """Riscrive la riga solo se nel foglio c'è ancora quel sollevamento."""
    ws = get_gsheet().worksheet(SOLLEVAMENTI)
    try:
        valori = ws.row_values(int(r["_row"]), value_render_option="UNFORMATTED_VALUE")
    except Exception:
        valori = []
    if not _riga_corrisponde(valori, r):
        invalidate_cache()
        return False
    ws.update(range_name=f"A{int(r['_row'])}:E{int(r['_row'])}",
              values=[[data.isoformat(), esercizio, float(peso), int(ripetizioni), note]],
              value_input_option="USER_ENTERED")
    invalidate_cache()
    return True


# ---------------------------------------------------------------- statistiche per le pagine
def record_per_ripetizioni(e, schemi=(1, 2, 3, 5, 10)):
    """Peso più alto sollevato per ogni numero di ripetizioni (x1, x3, x5…), con la data."""
    out = []
    for n in schemi:
        g = e[e["Ripetizioni"] == n]
        if not g.empty:
            b = g.loc[g["Peso"].idxmax()]
            out.append({"Rip.": f"×{n}", "Peso": float(b["Peso"]), "Data": b["Data"]})
    return out


def prossimo_obiettivo(massimale, passo=2.5):
    """Il prossimo peso da provare per un nuovo record: il massimale + un salto da 2,5 kg, arrotondato."""
    return arrotonda(massimale + passo, passo)
