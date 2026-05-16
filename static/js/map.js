v// ======================================
// Disaster Monitoring Dashboard Script
// ======================================

// Load disaster prediction + image
function loadDisasterData() {
    fetch("/get_image")
        .then(response => response.json())
        .then(data => {
            // Update image
            document.getElementById("disaster-image").src =
                data.image + "?t=" + new Date().getTime();

            // Update disaster type
            document.getElementById("disaster-type").innerText =
                "Type: " + data.type;

            // Update confidence
            document.getElementById("confidence").innerText =
                "Confidence: " + data.confidence + "%";

            // Update severity
            document.getElementById("severity").innerText =
                "Severity: " + data.severity + "/10";
        })
        .catch(error => {
            console.error("Error loading disaster data:", error);
        });
}


// Generate Safe Route
function getSafeRoute() {
    fetch("/safe_route")
        .then(response => response.json())
        .then(data => {
            document.getElementById("safe-route").innerText =
                "Safe Route: " + data.route;
        })
        .catch(error => {
            console.error("Error generating safe route:", error);
        });
}


// Evacuation Completion Form
function completeEvacuation() {
    const victims = prompt("Enter Number of Victims:");
    if (victims === null || victims.trim() === "") return;

    const rescued = prompt("Enter Number of Rescued People:");
    if (rescued === null || rescued.trim() === "") return;

    const severity = prompt("Enter Final Disaster Severity (1-10):");
    if (severity === null || severity.trim() === "") return;

    fetch("/complete_evacuation", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            victims: victims,
            rescued: rescued,
            final_severity: severity
        })
    })
    .then(response => response.json())
    .then(data => {
        alert(data.message);
    })
    .catch(error => {
        console.error("Error saving evacuation data:", error);
        alert("Failed to save evacuation data.");
    });
}


// Initial Load
loadDisasterData();

// Auto Refresh Every 5 Seconds
setInterval(loadDisasterData, 5000);