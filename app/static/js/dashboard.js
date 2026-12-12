
const API = "/api/v1";

let evaluationChart = null;
let evaluationResults = [];

const questionInput = document.getElementById("questionInput");
const askBtn = document.getElementById("askBtn");
const answerBox = document.getElementById("answerBox");
const askStatus = document.getElementById("askStatus");

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

// Ask MedGemma
askBtn.addEventListener("click", async () => {
    const question = questionInput.value.trim();

    if (question.length < 5) {
        askStatus.textContent = "Please enter a longer question.";
        return;
    }

    askBtn.disabled = true;
    askStatus.textContent = "MedGemma is generating an answer...";
    answerBox.classList.add("hidden");

    try {
        const response = await fetch(`${API}/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Request failed");
        }

        document.getElementById("modelName").textContent =
            `Model: ${data.model}`;

        document.getElementById("answerText").textContent =
            data.answer;

        answerBox.classList.remove("hidden");
        askStatus.textContent = "Response received.";

    } catch (error) {
        askStatus.textContent = `Error: ${error.message}`;
    } finally {
        askBtn.disabled = false;
    }
});

// Load the latest evaluation report
async function loadResults() {
    try {
        const response = await fetch(`${API}/evaluation/report`);

        if (!response.ok) {
            throw new Error("No evaluation report found yet.");
        }

        const data = await response.json();
        evaluationResults = data.results || [];

        const successful = evaluationResults.filter(
            item => item.evaluation
        );

        const average = successful.length
            ? successful.reduce(
                (sum, item) => sum + item.evaluation.score, 0
            ) / successful.length
            : null;

        document.getElementById("totalQuestions").textContent =
            evaluationResults.length;

        document.getElementById("successfulQuestions").textContent =
            successful.length;

        document.getElementById("averageScore").textContent =
            average === null ? "—" : `${average.toFixed(1)}%`;

        renderTable();
        renderChart();

    } catch (error) {
        document.getElementById("evaluationStatus").textContent =
            error.message;
    }
}

// Display evaluation results in the table
function renderTable() {
    const tbody = document.getElementById("resultsTable");

    if (!evaluationResults.length) {
        tbody.innerHTML =
            '<tr><td colspan="4">No evaluation results yet.</td></tr>';
        return;
    }

    tbody.innerHTML = evaluationResults.map((item, index) => {
        const score = item.evaluation
            ? `${item.evaluation.score}%`
            : "Error";

        return `
            <tr>
                <td>${escapeHTML(item.id)}</td>
                <td>${escapeHTML(item.question)}</td>
                <td>${escapeHTML(score)}</td>
                <td>
                    ${item.evaluation
                        ? `<button class="details-btn" data-index="${index}">
                            View
                           </button>`
                        : escapeHTML(item.error || "Unavailable")}
                </td>
            </tr>
        `;
    }).join("");
}

// Display a chart
function renderChart() {
    const successful = evaluationResults.filter(
        item => item.evaluation
    );

    const canvas = document.getElementById("evaluationChart");

    if (evaluationChart) {
        evaluationChart.destroy();
    }

    evaluationChart = new Chart(canvas, {
        type: "bar",
        data: {
            labels: successful.map(item => item.id),
            datasets: [{
                label: "Keyword coverage (%)",
                data: successful.map(
                    item => item.evaluation.score
                )
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    title: {
                        display: true,
                        text: "Coverage (%)"
                    }
                }
            }
        }
    });
}

// Show one evaluation's details
document.getElementById("resultsTable")
    .addEventListener("click", event => {
        const button = event.target.closest("[data-index]");

        if (!button) return;

        const item = evaluationResults[
            Number(button.dataset.index)
        ];

        if (!item || !item.evaluation) return;

        document.getElementById("detailAnswer").textContent =
            item.answer || "";

        document.getElementById("matchedPoints").innerHTML =
            (item.evaluation.matched_points || [])
                .map(point => `<li>${escapeHTML(point)}</li>`)
                .join("");

        document.getElementById("missingPoints").innerHTML =
            (item.evaluation.missing_points || [])
                .map(point => `<li>${escapeHTML(point)}</li>`)
                .join("");

        document.getElementById("detailBox")
            .classList.remove("hidden");

        document.getElementById("detailBox")
            .scrollIntoView({ behavior: "smooth" });
    });

// Run all dataset questions
document.getElementById("runEvaluationBtn")
    .addEventListener("click", async () => {
        const button = document.getElementById("runEvaluationBtn");
        const status = document.getElementById("evaluationStatus");

        button.disabled = true;
        status.textContent =
            "Evaluation running. This may take several minutes...";

        try {
            const response = await fetch(`${API}/evaluation/run`, {
                method: "POST"
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Evaluation failed");
            }

            status.textContent =
                `Evaluation completed. ${data.successful_cases} successful cases.`;

            await loadResults();

        } catch (error) {
            status.textContent = `Error: ${error.message}`;
        } finally {
            button.disabled = false;
        }
    });

document.getElementById("refreshBtn")
    .addEventListener("click", loadResults);

// Initial dashboard load
loadResults();
