const map = L.map('map').setView([52.2, 5.3], 8);

L.tileLayer('https://tiles.stadiamaps.com/tiles/alidade_smooth/{z}/{x}/{y}{r}.png', {
  maxZoom: 20,
  attribution: '&copy; OpenStreetMap contributors &copy; Stadia Maps'
}).addTo(map);

function blueScale(value, min, max) {
  value = Number(value);

  if (!Number.isFinite(value)) {
    return "#eeeeee";
  }

  // normalize 0-1
  let t = (value - min) / (max - min);

  // increase contrast
  t = Math.pow(t, 0.55);

  // stronger color range
  const start = [252, 252, 252];
  const end = [0, 85, 190];

  const r = Math.round(start[0] + t * (end[0] - start[0]));
  const g = Math.round(start[1] + t * (end[1] - start[1]));
  const b = Math.round(start[2] + t * (end[2] - start[2]));

  return `rgb(${r}, ${g}, ${b})`;
}

async function loadMunicipalities() {
  const response = await fetch("data/municipalities_2024.geojson");
  const geojson = await response.json();

  const scores = geojson.features
    .map(feature => feature.properties.income_score)
    .filter(score => score !== null && score !== undefined && !isNaN(score));

  const minScore = Math.min(...scores);
  const maxScore = Math.max(...scores);

  const municipalityLayer = L.geoJSON(geojson, {
    style: function (feature) {
      const score = feature.properties.income_score;

      return {
        color: "#666",
        weight: 1,
        fillColor: blueScale(score, minScore, maxScore),
        fillOpacity: 0.5
      };
    },

    onEachFeature: function (feature, layer) {
      const name = feature.properties.gemeentenaam;
      const code = feature.properties.gemeentecode;
      const income = feature.properties.income;
      const score = feature.properties.income_score;

      layer.bindPopup(`
        <strong>${name}</strong><br>
        Code: ${code}<br>
        Income: &euro;${income}k<br>
        Income score: ${score ? score.toFixed(1) : "No data"}
      `);
    }
  }).addTo(map);

  map.fitBounds(municipalityLayer.getBounds());
}

loadMunicipalities();