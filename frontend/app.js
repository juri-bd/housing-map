const map = L.map("map").setView([52.2, 5.3], 8);

let scoreGridLayer = null;

const canvasRenderer = L.canvas();

const factorWeights = {
  income_score: 25,
  affordability_score: 45,
  amenities_score: 30
};

L.tileLayer("https://tiles.stadiamaps.com/tiles/alidade_smooth/{z}/{x}/{y}{r}.png", {
  maxZoom: 20,
  attribution: "&copy; OpenStreetMap contributors &copy; Stadia Maps"
}).addTo(map);

function calculateWeightedScore(properties) {
  let total = 0;
  let totalWeight = 0;

  for (const [factor, weight] of Object.entries(factorWeights)) {
    const value = Number(properties[factor]);

    if (weight > 0 && Number.isFinite(value)) {
      total += value * weight;
      totalWeight += weight;
    }
  }

  if (totalWeight === 0) return null;

  return total / totalWeight;
}

function blueScale(value, min, max) {
  value = Number(value);

  if (!Number.isFinite(value)) {
    return "#ffffff";
  }

  let t = (value - min) / (max - min);
  t = Math.max(0, Math.min(1, t));

  const start = [255, 255, 255];
  const end = [0, 90, 255];

  const r = Math.round(start[0] + t * (end[0] - start[0]));
  const g = Math.round(start[1] + t * (end[1] - start[1]));
  const b = Math.round(start[2] + t * (end[2] - start[2]));

  return `rgb(${r}, ${g}, ${b})`;
}

function updateMapColors() {
  if (!scoreGridLayer) return;

  scoreGridLayer.eachLayer(layer => {
    const score = calculateWeightedScore(layer.options.data);

    layer.setStyle({
      fillColor: blueScale(score, 0, 100)
    });
  });
}

function setupControls() {
  const controls = [
    ["incomeToggle", "incomeWeight", "incomeWeightValue", "income_score"],
    ["affordabilityToggle", "affordabilityWeight", "affordabilityWeightValue", "affordability_score"],
    ["amenitiesToggle", "amenitiesWeight", "amenitiesWeightValue", "amenities_score"]
  ];

  controls.forEach(([buttonId, sliderId, labelId, factor]) => {
    const button = document.getElementById(buttonId);
    const slider = document.getElementById(sliderId);
    const label = document.getElementById(labelId);

    button.addEventListener("mousedown", () => {
      const isActive = button.dataset.active === "true";
      button.dataset.active = String(!isActive);

      factorWeights[factor] = !isActive ? Number(slider.value) : 0;

      updateMapColors();
    });

    slider.addEventListener("input", () => {
      label.textContent = slider.value;

      if (button.dataset.active === "true") {
        factorWeights[factor] = Number(slider.value);
        updateMapColors();
      }
    });
  });
}

async function loadScoreGrid() {
  const response = await fetch("data/score_grid_2024.json");
  const grid = await response.json();

  console.log("Grid points loaded:", grid.length);

  scoreGridLayer = L.layerGroup().addTo(map);

  grid.forEach(point => {
    const score = calculateWeightedScore(point);

    const circle = L.circle([point.lat, point.lng], {
      renderer: canvasRenderer,
      radius: 250,
      stroke: false,
      fillColor: blueScale(score, 0, 100),
      fillOpacity: 0.55,
      interactive: false
    });

    circle.options.data = point;
    circle.addTo(scoreGridLayer);
  });

  const bounds = L.latLngBounds(
    grid.map(point => [point.lat, point.lng])
  );

  map.fitBounds(bounds);
}

setupControls();
loadScoreGrid();