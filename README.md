# Massimali CrossFit

App Streamlit per registrare i sollevamenti (data, esercizio, peso, ripetizioni, note), calcolare il
massimale teorico e seguirne l'andamento. I dati stanno in un foglio Google, come nell'app del budget.

**Massimale teorico (1RM)**: formula di Epley, `peso × (1 + ripetizioni / 30)`. Con 1 ripetizione è il peso
stesso. Oltre le 10 ripetizioni la stima è poco affidabile.

## Pagine

* **Inserimento** (si apre per prima): data, esercizio (o uno nuovo), peso, ripetizioni, note. Avvisa se è un record.
* **Progressi**: per un esercizio, massimale teorico migliore, ultimo, miglior singola; grafico dell'andamento
  con la linea del record; tabella delle percentuali per i WOD; elenco di tutti gli inserimenti dal più recente.
* **Tutti i massimali**: il record di ogni esercizio in una tabella.

## 1. Google Sheets

1. Carica `Massimali CrossFit.xlsx` su Google Drive, aprilo e fai **File → Salva come Fogli Google**
   (serve un foglio Google vero, non il file Excel).
2. Controlla che ci siano le due schede **Sollevamenti** e **Esercizi**, con le intestazioni in riga 1.
   Puoi aggiungere o togliere esercizi direttamente nella scheda Esercizi.
3. **Condividi** il foglio con l'indirizzo dell'account di servizio, come **Editor**. È il campo `client_email`
   dei secrets dell'app del budget (finisce con `.iam.gserviceaccount.com`). Togli la spunta "Invia notifica".
4. Copia l'**ID del foglio** dall'indirizzo: è la parte tra `/d/` e `/edit`.

## 2. GitHub

1. Su github.com: **New repository** → nome `crossfit-streamlit` → **Private** → senza README → Create.
2. Dalla cartella dell'app, in un terminale:

```
git init
git add .
git commit -m "Prima versione"
git branch -M main
git remote add origin https://github.com/<tuo-utente>/crossfit-streamlit.git
git push -u origin main
```

Il `.gitignore` tiene fuori `service_account.json` e `.streamlit/secrets.toml`: le credenziali non vanno nel repo.

## 3. Streamlit Cloud

1. Su share.streamlit.io: **Create app** → repository `crossfit-streamlit`, branch `main`, file `app.py`.
2. **Advanced settings → Secrets**: incolla il contenuto di `.streamlit/secrets.toml.example`, mettendo:
   * in `sheet_id` l'ID copiato al punto 1.4;
   * al posto della sezione `[gcp_service_account]` di esempio, la stessa sezione dei secrets dell'app del budget.
3. **Deploy**. Poi in **Settings → Sharing** controlla che l'app sia visibile solo a te.

## In locale (facoltativo)

Crea `.streamlit/secrets.toml` con lo stesso contenuto dei secrets e lancia `streamlit run app.py`.
