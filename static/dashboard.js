const logs = document.getElementById("logs");
let polling = null;

async function fetchLogs() {
  const res = await fetch("/api/logs");
  if (!res.ok) return;

  const data = await res.json();
  if (!data.logs) return;

  logs.textContent = data.logs.join("\n");
}

async function runTest() {
  logs.textContent = "▶ Test started...\n";

  const fileInput = document.getElementById("yaml");
  const tokenInput = document.getElementById("token");

  if (!fileInput.files.length) {
    logs.textContent += "❌ Please upload YAML file\n";
    return;
  }

  const form = new FormData();
  form.append("yaml_file", fileInput.files[0]);
  form.append("token", tokenInput.value);

  const res = await fetch("/api/run-test", {
    method: "POST",
    body: form
  });

  if (!res.ok) {
    logs.textContent += "❌ Backend error\n";
    return;
  }

  if (polling) clearInterval(polling);
  polling = setInterval(fetchLogs, 1000);
}
