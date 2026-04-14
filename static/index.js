load_and_plot("blobs.csv");
createCentroidInputs(parseInt(document.getElementById("n_clusters").value));

// Plot
let svg = d3
  .select("svg#scatterplot")
  .attr("width", 500)
  .attr("height", 500)
  .style("background", "#eee");

// Reset the centroid points and step when you change inputs i.e. dataset, clusters
let state = {
  points: null,
  centroids: null,
  step: 0
};

// Reset for selecting new dataset
document.getElementById("dataset").addEventListener("change", function () {
  const selected = this.value;
  
  state.step = 0;
  state.points = null;
  state.centroids = null;
  document.getElementById("step").textContent = 0;
  
  load_and_plot(selected + ".csv");
});

// Reset for num cluster
document.getElementById("n_clusters").addEventListener("change", function () {
  const k = parseInt(this.value);

  state.step = 0;
  state.points = null;
  state.centroids = null;
  document.getElementById("step").textContent = 0;

  createCentroidInputs(k);
});

// Load dataset plot
function load_and_plot(filename) {
  d3.csv(`static/datasets/${filename}`, d3.autoType).then((data) => {
    
    // Clear prev plot
    svg.selectAll("*").remove();

    const xScale = d3.scaleLinear()
      .domain(d3.extent(data, d => d.x))
      .range([50, 450]);

    const yScale = d3.scaleLinear()
      .domain(d3.extent(data, d => d.y))
      .range([450, 50]);

    svg.selectAll("circle.data")
      .data(data)
      .join("circle")
      .attr("class", "data")
      .attr("r", 6)
      .attr("cx", d => xScale(d.x))
      .attr("cy", d => yScale(d.y))
      .attr("fill", "#333");
  });
}


// Utility function for POST requests to the backend.
async function post(url = "", data = {}) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
  return await response.json();
}

// Read dataset name and k from UI.
function getInputs() {
  const dataset = document.getElementById("dataset").value;
  const n_clusters = document.getElementById("n_clusters").value;
  return { dataset: dataset, n_clusters: parseInt(n_clusters) };
}

// Run k-means from scratch using the current centroid inputs.
function runKMeans() {
  const inputs = getInputs();
  const centroids = getCentroidsFromInputs(inputs.n_clusters);

  post("/your_route", {
    action: "run",
    dataset: inputs.dataset,
    n_clusters: inputs.n_clusters,
    centroids: centroids
  }).then((res) => {
    updatePlot(res, false);
  });
}

// Perform one iteration of k-means using the current centroids
function stepKMeans() {
  post("/your_route", {
    action: "step",
    centroids: state.centroids
  }).then((res) => updatePlot(res, true));
}

// Update plot with new points and centroids
// isStep = true means this was triggered by the step button
function updatePlot(data, isStep=false) {
  const points = data.points;
  const centroids = data.centroids;

  // Save new state for future steps
  state.points = points;
  state.centroids = centroids;

  if (isStep) {
    state.step += 1;
    document.getElementById("step").textContent = state.step;
  }

  const colorScale = d3.scaleOrdinal(d3.schemeCategory10);

  const xScale = d3.scaleLinear()
    .domain(d3.extent(points, d => d.x))
    .range([50, 450]);

  const yScale = d3.scaleLinear()
    .domain(d3.extent(points, d => d.y))
    .range([450, 50]);

  // Draw points
  svg.selectAll("circle.points")
    .data(points)
    .join("circle")
    .attr("class", "points")
    .attr("r", 6)
    .attr("cx", d => xScale(d.x))
    .attr("cy", d => yScale(d.y))
    .attr("fill", d => colorScale(d.color));

  // Draw centroids
  svg.selectAll("circle.centroids")
    .data(centroids)
    .join("circle")
    .attr("class", "centroids")
    .attr("r", 10)
    .attr("cx", d => xScale(d.x))
    .attr("cy", d => yScale(d.y))
    .attr("fill", "red");
}

// Create centroid input boxes
function createCentroidInputs(k) {
  const container = document.getElementById("centroid-inputs");
  container.innerHTML = "";

  // Create x/y input fields for each centroid
  for (let i = 0; i < k; i++) {
    const div = document.createElement("div");
    div.innerHTML = `
      Cluster ${i}: 
      x: <input type="number" id="centroid-x-${i}" value="0">
      y: <input type="number" id="centroid-y-${i}" value="0">
    `;
    container.appendChild(div);
  }

  // Reset step counter
  for (let i = 0; i < k; i++) {
    document.getElementById(`centroid-x-${i}`).addEventListener("input", resetStep);
    document.getElementById(`centroid-y-${i}`).addEventListener("input", resetStep);
  }
}

// Reset step counter function
function resetStep() {
  state.step = 0;
  state.points = null;
  state.centroids = null;
  document.getElementById("step").textContent = 0;
}

// Read centroid values from the input boxes
function getCentroidsFromInputs(k) {
  const centroids = [];
  for (let i = 0; i < k; i++) {
    const x = parseFloat(document.getElementById(`centroid-x-${i}`).value);
    const y = parseFloat(document.getElementById(`centroid-y-${i}`).value);
    centroids.push({ x: x, y: y });
  }
  return centroids;
}
