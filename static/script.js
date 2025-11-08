document.addEventListener("DOMContentLoaded", function () {
  const scanFileButton = document.getElementById("scan-file-button");
  const deepScanButton = document.getElementById("deep-scan-button");
  const fileInput = document.getElementById("file");
  const spinner = document.getElementById("loading-spinner");
  const deepSpinner = document.getElementById("deep-scan-spinner");
  const results = document.getElementById("scan-results");

  function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute("content") : "";
  }

  function showSpinner(el) { el.style.display = "block"; }
  function hideSpinner(el) { el.style.display = "none"; }

  scanFileButton.addEventListener("click", function () {
    if (!fileInput.files || fileInput.files.length === 0) {
      results.innerHTML = "<h2>Scan Results</h2><p>Please choose a file first.</p>";
      return;
    }
    const file = fileInput.files[0];
    const form = new FormData();
    form.append("file", file);

    const csrf = getCsrfToken();
    showSpinner(spinner);

    fetch("/api/scan-file", {
      method: "POST",
      headers: {
        "X-CSRFToken": csrf
      },
      body: form,
    })
    .then(r => r.json())
    .then(data => {
      hideSpinner(spinner);
      if (data.ok) {
        results.innerHTML = `<h2>Scan Results</h2><p>No threats found. File saved as ${'${'}data.filename${'}'}.</p>`;
      } else if (data.infected) {
        results.innerHTML = `<h2>Scan Results</h2><p style="color:red">Threats found! Output: ${'${'}escapeHtml(data.output)${'}'}</p>`;
      } else {
        results.innerHTML = `<h2>Scan Results</h2><p style="color:orange">Error: ${'${'}escapeHtml(data.message || data.details || 'Unknown')${'}'}</p>`;
      }
    })
    .catch(err => {
      hideSpinner(spinner);
      results.innerHTML = `<h2>Scan Results</h2><p style="color:orange">Network or server error.</p>`;
      console.error(err);
    });
  });

  deepScanButton.addEventListener("click", function () {
    const csrf = getCsrfToken();
    showSpinner(deepSpinner);
    fetch("/api/deep-scan", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrf
      },
      body: JSON.stringify({ action: "deep" })
    }).then(r => r.json())
      .then(data => {
        hideSpinner(deepSpinner);
        results.innerHTML = `<h2>Deep Scan Result</h2><pre>${'${'}escapeHtml(JSON.stringify(data, null, 2))${'}'}</pre>`;
      })
      .catch(err => {
        hideSpinner(deepSpinner);
        results.innerHTML = `<h2>Deep Scan Result</h2><p style="color:orange">Error running deep scan.</p>`;
        console.error(err);
      });
  });

  // small helper to avoid XSS when inserting untrusted text
  function escapeHtml(unsafe) {
    if (!unsafe) return "";
    return String(unsafe)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }
});
