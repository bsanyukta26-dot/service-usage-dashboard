
const serviceFilter = document.getElementById("service-filter");
const message = document.getElementById("message");

async function fetchJSON(url) {
    const response = await fetch(url);

    if (!response.ok) {
        throw new Error("Could not load dashboard data");
    }

    return response.json();
}

async function loadServices() {
    const data = await fetchJSON("/api/services");

    data.services.forEach(service => {
        const option = document.createElement("option");
        option.value = service;
        option.textContent = service;
        serviceFilter.appendChild(option);
    });
}

function formatNumber(number) {
    return Number(number).toLocaleString("en-US");
}

async function loadDashboard() {
    message.textContent = "";

    try {
        const service = serviceFilter.value;
        const query = service
            ? "?service=" + encodeURIComponent(service)
            : "";

        const results = await Promise.all([
            fetchJSON("/api/summary" + query),
            fetchJSON("/api/usage" + query)
        ]);

        const summary = results[0];
        const records = results[1].records;

        document.getElementById("total-requests").textContent =
            formatNumber(summary.total_requests);

        document.getElementById("error-rate").textContent =
            summary.error_rate_percent + "%";

        document.getElementById("total-cost").textContent =
            "$" + summary.total_cost_usd.toLocaleString("en-US", {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            });

        renderChart(records);
        renderTable(records);
        renderQuality(summary.data_quality);

    } catch (error) {
        message.textContent = error.message;
    }
}

function renderChart(records) {
    const chart = document.getElementById("usage-chart");
    chart.innerHTML = "";

    const dailyUsage = {};

    records.forEach(record => {
        dailyUsage[record.date] =
            (dailyUsage[record.date] || 0) + record.requests;
    });

    const dates = Object.keys(dailyUsage).sort();

    const maximum = Math.max(...Object.values(dailyUsage), 1);

    dates.forEach(date => {
        const column = document.createElement("div");
        column.className = "chart-column";

        const bar = document.createElement("div");
        bar.className = "chart-bar";

        const height = (dailyUsage[date] / maximum) * 100;
        bar.style.height = height + "%";
        bar.title = formatNumber(dailyUsage[date]) + " requests";

        const label = document.createElement("span");
        label.className = "chart-label";
        label.textContent = date.slice(8);

        column.appendChild(bar);
        column.appendChild(label);
        chart.appendChild(column);
    });
}

function renderTable(records) {
    const table = document.getElementById("usage-table");
    table.innerHTML = "";

    records.forEach(record => {
        const row = document.createElement("tr");

        const values = [
            record.date,
            record.service,
            record.region,
            formatNumber(record.requests),
            formatNumber(record.errors),
            record.p95_ms === null ? "N/A" : record.p95_ms,
            record.cost_usd === null
                ? "Excluded"
                : record.cost_usd.toFixed(2)
        ];

        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        table.appendChild(row);
    });
}

function renderQuality(quality) {
    document.getElementById("quality-message").textContent =
        "Processed " + quality.original_records +
        " original records. Removed " +
        quality.duplicates_removed +
        " duplicate record(s), found " +
        quality.missing_latency_values +
        " missing latency value(s), excluded " +
        quality.negative_cost_values +
        " negative cost value(s), and normalized " +
        quality.normalized_service_names +
        " service name(s). " +
        quality.cleaned_records +
        " records remain after cleaning.";
}

serviceFilter.addEventListener("change", loadDashboard);

async function initializeDashboard() {
    try {
        await loadServices();
        await loadDashboard();
    } catch (error) {
        message.textContent = error.message;
    }
}

initializeDashboard();
