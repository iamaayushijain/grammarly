# Grammar & Paraphrase Helper – Chrome Extension

A lightweight Chrome extension that lets you right-click/ select text on any webpage and quickly either:

1. Correct its grammar using the local API (`/grammar/correct`)
2. Paraphrase it (`/paraphrase`)

## How it works

• **Selection** – When you highlight text, a small popup appears with two buttons.
• **Action** – Click *Correct Grammar* or *Paraphrase*.
• **Loader** – The clicked button turns into an hourglass while the extension calls your FastAPI backend running on `http://localhost:8000`.
• **Replace** – When the response is back, the selected text in the page is replaced by the corrected / paraphrased version.

## Install (developer mode)

1. Build & run the backend:
   ```bash
   uvicorn app.api:app --reload
   ```
2. Open Chrome → `chrome://extensions` → *Developer mode* ON → *Load unpacked* → select the `chrome_extension/` folder.
3. Browse any page, select some text, and use the popup.

## Customising
• If your backend is not on `localhost:8000`, change `API_BASE` in `background.js` and add the URL to `host_permissions` in `manifest.json`.
