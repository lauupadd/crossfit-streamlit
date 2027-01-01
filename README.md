# Massimali CrossFit

App Streamlit per registrare i sollevamenti (data, esercizio, peso, ripetizioni, note), calcolare il
massimale teorico e seguirne l'andamento. I dati stanno in un foglio Google, come nell'app del budget.

**Massimale teorico (1RM)**: formula di Epley, `peso × (1 + ripetizioni / 30)`. Con 1 ripetizione è il peso
stesso. Oltre le 10 ripetizioni la stima è poco affidabile.

## Pagine

* **Inserisci** (si apre per prima): esercizi recenti in un tocco, peso già proposto (l'ultimo usato),
  ripetizioni con un tocco, anteprima del massimale e festa quando è un record.
* **Record**: una card per esercizio con il massimale teorico, i PR degli ultimi 30 giorni, le settimane
  di fila e il calendario degli allenamenti.
* **Esercizio**: massimale e prossimo PR, migliori ×1/×2/×3/×5/×10, grafico dell'andamento, calcolatore
  "quanto carico?" (percentuale → kg → dischi per lato, bilanciere da 15 o 20 kg), storico modificabile.

Tema scuro e colori in `.streamlit/config.toml`, stile delle card in `stile.py`.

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
3. **Deploy**. L'app sarà pubblica (Community Cloud ammette una sola app privata, già usata dal budget):
   la protegge la password o l'accesso Google, vedi sotto.

## 4. Protezione dell'app

Scegli una delle due, nei Secrets (le righe senza `[...]` vanno **in cima**, prima di `[gcp_service_account]`).

**A) Password** (la più semplice): `app_password = "la-tua-password"`. All'apertura l'app chiede la password.

**B) Accesso con Google** (solo il tuo account entra):
1. Google Cloud Console, progetto `gc-budgeting-streamlit` → **API e servizi → Schermata consenso OAuth**:
   tipo *Esterno*, nome app, la tua email; in **Utenti di test** aggiungi la tua email.
2. **Credenziali → Crea credenziali → ID client OAuth** → tipo *Applicazione web*. In **URI di reindirizzamento
   autorizzati** metti `https://<nome-app>.streamlit.app/oauth2callback` (l'indirizzo della tua app + `/oauth2callback`).
3. Copia **ID client** e **Client secret** nei Secrets, nella sezione `[auth]` dell'esempio, con
   `redirect_uri` uguale all'URI del punto 2 e `cookie_secret` una stringa lunga a caso.
4. Metti `allowed_emails = ["tua.email@gmail.com"]` in cima ai Secrets e togli `app_password`.

Se ci sono entrambe, vince l'accesso Google.

## In locale (facoltativo)

Crea `.streamlit/secrets.toml` con lo stesso contenuto dei secrets e lancia `streamlit run app.py`.
