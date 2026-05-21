const map = L.map('map').setView([52.2, 5.3], 8);

L.tileLayer('https://tiles.stadiamaps.com/tiles/alidade_smooth/{z}/{x}/{y}{r}.png', {
  maxZoom: 20,
  attribution: '&copy; OpenStreetMap contributors &copy; Stadia Maps'
}).addTo(map);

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

function formatNumber(value, decimals = 1) {
  value = Number(value);

  if (!Number.isFinite(value)) {
    return "No data";
  }

  return value.toFixed(decimals);
}

async function loadMunicipalities() {
  const response = await fetch("data/municipalities_2024.geojson");
  const geojson = await response.json();

  const scores = geojson.features
    .map(feature => feature.properties.final_score)
    .filter(score => score !== null && score !== undefined && !isNaN(score));

  const minScore = Math.min(...scores);
  const maxScore = Math.max(...scores);

  const municipalityLayer = L.geoJSON(geojson, {
    style: function (feature) {
      const score = feature.properties.final_score;
      const isWaterArea = feature.properties.is_water_area;

      return {
        color: isWaterArea ? "transparent" : "#bfbfbf",
        weight: isWaterArea ? 0 : 0.3,
        fillColor: isWaterArea ? "transparent" : blueScale(score, minScore, maxScore),
        fillOpacity: isWaterArea ? 0 : 1
      };
    },

    onEachFeature: function (feature, layer) {
      const name = feature.properties.gemeentenaam;
      const code = feature.properties.gemeentecode;

      const income = feature.properties.income;
      const housingValue = feature.properties.housing_value;
      const affordabilityRatio = feature.properties.affordability_ratio;
      const incomeScore = feature.properties.income_score;
      const finalScore = feature.properties.final_score;

      layer.bindPopup(`
        <strong>${name}</strong><br>
        Code: ${code}<br>
        Income: &euro;${formatNumber(income)}k<br>
        Housing value: &euro;${formatNumber(housingValue)}k<br>
        Affordability ratio: ${formatNumber(affordabilityRatio)}x<br>
        Income score: ${formatNumber(incomeScore)}<br>
        Final score: ${formatNumber(finalScore)}
      `);
    }
  }).addTo(map);

  map.fitBounds(municipalityLayer.getBounds());
}

loadMunicipalities();