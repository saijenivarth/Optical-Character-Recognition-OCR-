async function submitForm(form, endpoint, outputElement) {
  const formData = new FormData(form);
  outputElement.textContent = "Processing...";

  try {
    const response = await fetch(`http://localhost:8000${endpoint}`, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Request failed (${response.status})`);
    }

    const payload = await response.json();
    outputElement.textContent = JSON.stringify(payload, null, 2);
  } catch (error) {
    outputElement.textContent = `Error: ${error.message}`;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const extractForm = document.getElementById("extractForm");
  const verifyForm = document.getElementById("verifyForm");

  extractForm.addEventListener("submit", (event) => {
    event.preventDefault();
    submitForm(extractForm, "/api/ocr/extract", document.getElementById("extractOutput"));
  });

  verifyForm.addEventListener("submit", (event) => {
    event.preventDefault();
    submitForm(verifyForm, "/api/ocr/verify", document.getElementById("verifyOutput"));
  });
});

