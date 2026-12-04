const resumeForm = document.getElementById("resumeForm");
const resumeZip = document.getElementById("resumeZip");
const jobDescription = document.getElementById("jobDescription");
const resultDiv = document.getElementById("result");
const statusMessage = document.getElementById("statusMessage");
const screenButton = document.getElementById("screenButton");

// Prevent form refresh
resumeForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const zipFile = resumeZip.files[0];
    const jd = jobDescription.value.trim();

    if (!zipFile) {
        statusMessage.textContent = "Please upload a ZIP folder.";
        return;
    }

    if (!zipFile.name.toLowerCase().endsWith(".zip")) {
        statusMessage.textContent = "Please select a valid ZIP file.";
        return;
    }

    if (!jd) {
        statusMessage.textContent = "Please enter the Job Description.";
        return;
    }

    // Create FormData
    const formData = new FormData();

    formData.append("zip_file", zipFile);
    formData.append("job_description", jd);

    // Loading message
    statusMessage.textContent = "Screening resumes with BERT. Please wait...";
    resultDiv.innerHTML = "";

    screenButton.disabled = true;
    screenButton.textContent = "Screening...";

    try {

        // Send ZIP file and JD to FastAPI
        const response = await fetch(
            "http://127.0.0.1:8000/upload-zip", {
                method: "POST",
                body: formData
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || data.message || "Screening failed.");
        }

        // Display summary
        statusMessage.textContent =
            `Screening completed! ${data.screened_count} resumes analyzed.`;

        // Display results
        displayResults(data);

    } catch (error) {

        statusMessage.textContent = error.message;
        console.error(error);

    } finally {
        screenButton.disabled = false;

        if (statusMessage.textContent.includes("Screening completed!")) {
            screenButton.textContent = "Screening Completed";
        } else {
            screenButton.textContent = "Screen All Resumes";
        }
    }

});


// Escape dynamic text to prevent HTML injection
function escapeHTML(value) {
    return String(value || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}


// Display ranked candidates
function displayResults(data) {

    const candidates = data.results || [];

    if (candidates.length === 0) {

        resultDiv.innerHTML = `
            <div class="results-card">
                <h2>No resumes were successfully screened.</h2>
            </div>
        `;

        return;
    }

    let rows = "";

    candidates.forEach(candidate => {

        const score = Number(candidate.match_percentage).toFixed(2);

        const skills = (candidate.matched_skills || [])
            .map(skill =>
                `<span class="skill-badge">${escapeHTML(skill)}</span>`
            )
            .join("");

        rows += `
            <tr>
                <td><span class="rank-badge">${candidate.rank}</span></td>
                <td>${escapeHTML(candidate.candidate_name)}</td>
                <td>${escapeHTML(candidate.email)}</td>
                <td>${escapeHTML(candidate.phone)}</td>
                <td>
                    <div class="score-bar">
                        <div class="score-fill" style="width: ${Math.max(0, Math.min(100, Number(score)))}%"></div>
                    </div>
                    <strong>${score}%</strong>
                </td>
                <td>${skills || "No matched skills detected"}</td>
                <td>${escapeHTML(candidate.filename)}</td>
            </tr>
        `;

    });

    resultDiv.innerHTML = `
        <section class="results-card">

            <div class="results-header">
                <h2>Candidate Ranking Dashboard</h2>
                <p>Candidates ranked by BERT Resume-JD Similarity</p>
            </div>

            <div class="summary-grid">

                <div class="summary-box">
                    <h3>${data.total_resumes}</h3>
                    <p>Total Resumes</p>
                </div>

                <div class="summary-box">
                    <h3>${data.screened_count}</h3>
                    <p>Successfully Screened</p>
                </div>

                <div class="summary-box">
                    <h3>${data.failed_count}</h3>
                    <p>Failed Resumes</p>
                </div>

            </div>

            <div class="table-container">

                <table>

                    <thead>
                        <tr>
                            <th>Rank</th>
                            <th>Candidate</th>
                            <th>Email</th>
                            <th>Phone</th>
                            <th>BERT Similarity</th>
                            <th>Matched Skills</th>
                            <th>Resume File</th>
                        </tr>
                    </thead>

                    <tbody>
                        ${rows}
                    </tbody>

                </table>

            </div>

        </section>
    `;

}