import os
import tempfile
from flask import Flask, render_template, request, jsonify, current_app
from flask_wtf import CSRFProtect
from werkzeug.utils import secure_filename
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman

# Simulated-scan version: no ClamAV required.
UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
MAX_CONTENT_LENGTH = 25 * 1024 * 1024  # 25 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__, static_folder="static", template_folder="templates")
app.config.update(
    SECRET_KEY=os.environ.get("FLASK_SECRET_KEY", "replace-with-secure-random-in-prod"),
    UPLOAD_FOLDER=UPLOAD_FOLDER,
    MAX_CONTENT_LENGTH=MAX_CONTENT_LENGTH,
    WTF_CSRF_TIME_LIMIT=None,
)

# Basic security headers via Talisman (CSP kept permissive for demo; tighten in production)
Talisman(app, content_security_policy={
    "default-src": ["'self'"],
    "img-src": ["'self'", "data:", "https:"],
    "script-src": ["'self'"],
    "style-src": ["'self'", "'unsafe-inline'"]
})

csrf = CSRFProtect(app)
limiter = Limiter(app, key_func=get_remote_address, default_limits=["30 per minute", "500 per day"])

def simulated_scan(file_path: str) -> dict:
    """Simulate a scan: small files are 'clean', and 5% of files are 'infected' randomly."""
    import random, os
    size = os.path.getsize(file_path)
    # deterministic-ish: use size + random seed for demo
    infected = random.random() < 0.05  # 5% chance infected
    if infected:
        return {"status": "infected", "output": "SimulatedVirus.TestSignature"}
    return {"status": "clean", "output": "Simulated: OK"}

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/scan-file", methods=["POST"]) 
@limiter.limit("10/minute")
def scan_file():
    if 'file' not in request.files:
        return jsonify({"ok": False, "message": "No file part"}), 400
    f = request.files['file']
    if f.filename == "": 
        return jsonify({"ok": False, "message": "No file selected"}), 400

    filename = secure_filename(f.filename)
    if filename == "": 
        return jsonify({"ok": False, "message": "Invalid filename"}), 400

    # Save to temp file for scanning
    temp_fd, temp_path = tempfile.mkstemp(prefix="upload_", dir=current_app.config['UPLOAD_FOLDER'])
    os.close(temp_fd)
    try:
        f.save(temp_path)
        # Simulated scan
        scan_result = simulated_scan(temp_path)
        if scan_result["status"] == "infected":
            os.remove(temp_path)
            return jsonify({"ok": False, "infected": True, "output": scan_result["output"]}), 200
        else:
            final_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            # avoid overwrite
            if os.path.exists(final_path):
                base, ext = os.path.splitext(filename)
                filename = f"{base}_{int(os.stat(final_path).st_mtime)}{ext}"
                final_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            os.rename(temp_path, final_path)
            return jsonify({"ok": True, "infected": False, "filename": filename}), 200
    except Exception as e:
        try:
            os.remove(temp_path)
        except Exception:
            pass
        return jsonify({"ok": False, "message": f"Server error: {e}"}), 500

@app.route("/api/deep-scan", methods=["POST"]) 
@limiter.limit("2/minute")
def deep_scan():
    # Simulated deep scan of uploads folder: iterate files and run simulated_scan
    results = {}
    for fn in os.listdir(current_app.config['UPLOAD_FOLDER']):
        path = os.path.join(current_app.config['UPLOAD_FOLDER'], fn)
        try:
            r = simulated_scan(path)
            results[fn] = r
        except Exception as e:
            results[fn] = {"status": "error", "output": str(e)}
    return jsonify({"status": "done", "files": results}), 200

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
