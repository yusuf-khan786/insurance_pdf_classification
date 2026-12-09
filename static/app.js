const form = document.getElementById("upload-form");
const fileInput = document.getElementById("pdf-file");
const fileName = document.getElementById("file-name");
const errorBox = document.getElementById("error-box");
const resultBox = document.getElementById("result-box");
const button = document.getElementById("predict-button");

fileInput.addEventListener("change", () => {
    fileName.textContent = fileInput.files.length ? fileInput.files[0].name : "No file selected";
});

document.getElementById("reset-button").addEventListener("click", () => {
    form.reset();
    fileName.textContent = "No file selected";
    resultBox.classList.add("d-none");
    errorBox.classList.add("d-none");
});

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    errorBox.classList.add("d-none");
    resultBox.classList.add("d-none");

    if (!fileInput.files.length) {
        errorBox.textContent = "Please select a PDF file.";
        errorBox.classList.remove("d-none");
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);
    button.disabled = true;
    button.textContent = "Processing...";

    try {
        const response = await fetch("/predict", {
            method: "POST",
            body: formData
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.detail || "Prediction failed.");
        }

        document.getElementById("predicted-category").textContent = data.predicted_category;
        const confidencePercent = Math.round(data.confidence * 100);
        const confidenceBar = document.getElementById("confidence-bar");
        confidenceBar.style.width = `${confidencePercent}%`;
        confidenceBar.textContent = `${confidencePercent}%`;
        resultBox.classList.remove("d-none");
    } catch (error) {
        errorBox.textContent = error.message;
        errorBox.classList.remove("d-none");
    } finally {
        button.disabled = false;
        button.textContent = "Upload and Predict";
    }
});
