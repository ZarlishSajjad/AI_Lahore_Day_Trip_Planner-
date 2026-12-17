
const form = document.getElementById("tripForm");
const statusBox = document.getElementById("status");
const itinerary = document.getElementById("itinerary");
const submitBtn = document.getElementById("submitBtn");

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, function (char) {
        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };
        return entities[char];
    });
}

function displayItinerary(value) {
    const textValue = typeof value === "string"
        ? value
        : JSON.stringify(value, null, 2);

    const safeText = escapeHTML(textValue);

    const linkedText = safeText.replace(
        /(https?:\/\/[^\s<]+)/g,
        '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>'
    );

    itinerary.innerHTML = linkedText;
}

form.addEventListener("submit", async function(event) {
    event.preventDefault();

    const budget = Number(document.getElementById("budget").value);
    const hours = Number(document.getElementById("hours").value);

    if (!budget || budget <= 0 || !hours || hours <= 0) {
        statusBox.textContent =
            "Please enter a valid budget and available time.";
        return;
    }

    const payload = {
        budget: budget,
        available_hours: hours,
        preference: document.getElementById("preference").value,
        search_web: document.getElementById("searchWeb").checked,
        visit_date: document.getElementById("visitDate").value || null,
        start_time: document.getElementById("startTime").value || "09:00",
        user_request: document.getElementById("userRequest").value.trim()
    };

    statusBox.textContent = "Planning your trip...";
    itinerary.textContent = "";
    submitBtn.disabled = true;

    try {
        const response = await fetch("http://127.0.0.1:8000/plan", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Request failed.");
        }

        displayItinerary(
            data.itinerary ?? data.detail ?? data
        );

        statusBox.textContent = "Trip planning completed!";

    } catch (error) {
        statusBox.textContent =
            "Unable to connect: " + error.message;
    } finally {
        submitBtn.disabled = false;
    }
});
