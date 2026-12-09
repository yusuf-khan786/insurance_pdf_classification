const form = document.getElementById("upload-form");
const fileInput = document.getElementById("pdf-file");
const fileName = document.getElementById("file-name");
const errorBox = document.getElementById("error-box");
const resultBox = document.getElementById("result-box");
const button = document.getElementById("predict-button");
const dropZone = document.getElementById("drop-zone");
const dropTitle = document.getElementById("drop-title");

function updateSelectedFile(file) {
    if (!file) {
        fileName.textContent = "or click to browse your files";
        dropTitle.textContent = "Drop your PDF here";
        return;
    }
    fileName.textContent = file.name;
    dropTitle.textContent = "PDF selected";
}

fileInput.addEventListener("change", () => {
    updateSelectedFile(fileInput.files[0]);
});

document.getElementById("reset-button").addEventListener("click", () => {
    form.reset();
    updateSelectedFile(null);
    resultBox.classList.add("d-none");
    errorBox.classList.add("d-none");
});

["dragenter", "dragover"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (event) => {
        event.preventDefault();
        dropZone.classList.add("dragging");
    });
});

["dragleave", "drop"].forEach((eventName) => {
    dropZone.addEventListener(eventName, (event) => {
        event.preventDefault();
        dropZone.classList.remove("dragging");
    });
});

dropZone.addEventListener("drop", (event) => {
    const file = event.dataTransfer.files[0];
    if (!file) return;
    if (!file.name.toLowerCase().endsWith(".pdf")) {
        errorBox.textContent = "Only PDF files are supported.";
        errorBox.classList.remove("d-none");
        return;
    }
    const transfer = new DataTransfer();
    transfer.items.add(file);
    fileInput.files = transfer.files;
    updateSelectedFile(file);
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
    button.querySelector("span").textContent = "Analyzing...";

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
        document.getElementById("confidence-value").textContent = `${confidencePercent}%`;
        confidenceBar.style.width = `${confidencePercent}%`;
        resultBox.classList.remove("d-none");
        resultBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
    } catch (error) {
        errorBox.textContent = error.message;
        errorBox.classList.remove("d-none");
    } finally {
        button.disabled = false;
        button.querySelector("span").textContent = "Analyze Document";
    }
});
