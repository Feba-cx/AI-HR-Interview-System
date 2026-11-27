document.addEventListener("DOMContentLoaded", function () {

    fetch("/dashboard_data")

    .then(response => {

        if (!response.ok) {
            throw new Error("Failed to load dashboard data.");
        }

        return response.json();

    })

    .then(data => {

        console.log("Dashboard Data:", data);

        // Statistics
        document.getElementById("candidates").textContent =
            data.total_candidates;

        document.getElementById("interviews").textContent =
            data.total_interviews;

        document.getElementById("score").textContent =
            Number(data.average_score).toFixed(2);

        document.getElementById("violations").textContent =
            data.total_violations;

        // Candidate Table
        let table = document.getElementById("candidateTable");

        table.innerHTML = "";

        if (data.recent_candidates.length === 0) {

            table.innerHTML =
            `
            <tr>
                <td colspan="2" style="text-align:center;">
                    No candidates found.
                </td>
            </tr>
            `;

        }

        else {

            data.recent_candidates.forEach(candidate => {

                table.innerHTML +=
                `
                <tr>
                    <td>${candidate.name}</td>
                    <td>${candidate.email}</td>
                </tr>
                `;

            });

        }

    })

    .catch(error => {

        console.error(error);

        alert("Unable to load dashboard data.");

    });

});