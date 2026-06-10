document.addEventListener("DOMContentLoaded", () => {
    animateProgressBars();
    wirePrintButton();
    wireSubmitState();
});

function animateProgressBars() {
    const bars = document.querySelectorAll(".progress-fill");
    if (!bars.length) {
        return;
    }

    requestAnimationFrame(() => {
        bars.forEach((bar) => {
            const width = Number(bar.getAttribute("data-width") || 0);
            bar.style.width = `${Math.max(0, Math.min(100, width))}%`;
        });
    });
}

function wirePrintButton() {
    const button = document.getElementById("printButton");
    if (!button) {
        return;
    }

    button.addEventListener("click", () => {
        window.print();
    });
}

function wireSubmitState() {
    const form = document.getElementById("analysisForm");
    const submitButton = document.getElementById("submitButton");

    if (!form || !submitButton) {
        return;
    }

    form.addEventListener("submit", () => {
        submitButton.disabled = true;
        submitButton.textContent = "Analyzing...";
    });
}
