document.getElementById("travelForm").addEventListener("submit", async function(e) {
    e.preventDefault();

    const budget = document.getElementById("budget").value;
    const days = document.getElementById("days").value;
    const people = document.getElementById("people").value;
    const destination = document.getElementById("destination").value;
    const travel_type = document.getElementById("travel_type").value;

    document.getElementById("loading").classList.remove("hidden");
    document.getElementById("result").innerText = "";

    const response = await fetch("/generate", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            budget,
            days,
            people,
            destination,
            travel_type
        })
    });

    const data = await response.json();

    document.getElementById("loading").classList.add("hidden");
    document.getElementById("result").innerText = data.result;
});