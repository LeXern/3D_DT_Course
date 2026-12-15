// Request updated information every 60 seconds
const REFRESH_MS = 60000;

// Find an HTML element using its ID
const el = (id) => document.getElementById(id);

let busy = false;
let map;
let marker;

// Display the sensor on the map
function showMap(data) {
  const { latitude, longitude } = data;

  // Display coordinates
  el("coordinates").textContent =
    `Latitude ${latitude}, longitude ${longitude}`;

  // Create a link to OpenStreetMap
  const link = el("map-link");
  link.href =
    `https://www.openstreetmap.org/?mlat=${latitude}&mlon=${longitude}#map=15/${latitude}/${longitude}`;
  link.hidden = false;

  // Check whether Leaflet is available
  if (!window.L) {
    el("map-status").textContent =
      "Map library unavailable. Use the location link above.";
    return;
  }

  // Create the map only once
  if (!map) {
    map = L.map("map").setView([latitude, longitude], 14);
    L.tileLayer(
      "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
      {
        attribution:
          '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 19
      }
    ).addTo(map);
    marker = L.circleMarker(
      [latitude, longitude],
      { radius: 12 }
    ).addTo(map);
  }

  // Display temperature information on the map marker
  const label = document.createElement("span");
  label.textContent =
    `${data.source_name}: ${data.latest.temperature_c.toFixed(1)} °C`;
  marker.bindPopup(label);
  el("map-status").textContent =
    "Published sensor coordinates; location precision is not guaranteed.";
}

// Request sensor information from our FastAPI backend
async function refreshTwin() {
  if (busy) return;
  busy = true;
  try {
    // Request data from our Python API
    const response = await fetch("/api/twin", {
      cache: "no-store",
      signal: AbortSignal.timeout(75000)
    });

    // Check for an unsuccessful response
    if (!response.ok) {
      throw new Error(`Server returned ${response.status}`);
    }

    // Convert JSON into a JavaScript object
    const data = await response.json();

    // Update sensor information on the page
    el("connection").textContent =
      `${data.source_status} · ${data.data_status}`;
    el("site").textContent = data.source_name;
    el("temperature").textContent =
      `${data.latest.temperature_c.toFixed(1)} °C`;
    el("condition").textContent =
      `${data.condition} (${data.threshold_c} °C)`;
    el("observed").textContent =
      `Observation (UTC): ${data.latest.observed_at}`;
    el("fetched").textContent =
      `Last successful source check (UTC): ${data.fetched_at}`;
    el("source").textContent =
      `Sensor listed by RIVM: ${data.sensor_model}`;

    // Change the panel border if the information is old
    const current =
      data.data_status === "Recent observation" &&
      data.source_status === "Last source request succeeded";
    el("twin").style.borderColor =
      current ? "#246a73" : "#8a5a17";

    // Clear the previous observation table
    el("history").replaceChildren();

    // Add the recent temperature observations
    for (const observation of [...data.history].reverse()) {
      const row = document.createElement("tr");
      for (const value of [
        observation.observed_at,
        observation.temperature_c.toFixed(1)
      ]) {
        const cell = document.createElement("td");
        cell.textContent = value;
        row.append(cell);
      }
      el("history").append(row);
    }

    // Update the sensor map
    showMap(data);
  } catch (error) {
    el("connection").textContent =
      `Update failed: ${error.message}. Displayed values may be old.`;
    el("twin").style.borderColor = "#8a5a17";
  } finally {
    busy = false;
  }
}

// Request data when the page opens
refreshTwin();

// Repeat requests approximately every 60 seconds
setInterval(refreshTwin, REFRESH_MS);
