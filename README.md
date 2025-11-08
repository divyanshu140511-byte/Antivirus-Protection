# Antivirus Defense System (Simulated)

This is a simulated version of the Antivirus Flask app you requested. It **does not** perform real antivirus scanning — it simulates scans so you can test the frontend/backend flow without installing ClamAV.

## Contents
- `app.py` — Flask app with simulated scanning endpoints.
- `templates/index.html` — Jinja2 template (adapted from your HTML).
- `static/` — CSS and JS for the frontend.
- `requirements.txt` — Python packages required for the demo.

## Run locally
1. Create a virtualenv and activate it.
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   python app.py
   ```
4. Open http://127.0.0.1:5000 in your browser.
