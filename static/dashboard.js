const grid = document.querySelector("main");
const settings = grid.dataset;
const charts = [...document.querySelectorAll(".chart")];
const connection = document.querySelector("#connection-status");
const updated = document.querySelector("#last-updated");
const options = {scrollZoom: true, displayModeBar: true, displaylogo: false, responsive: true};
grid.style.setProperty("--height", settings.height + "px");

async function refresh() {
  const start = performance.now();
  try {
    const response = await fetch(settings.url, {cache: "no-store"});
    if (!response.ok) throw new Error("Unable to refresh MT5 data");
    const {figures, updated: timestamp} = await response.json();
    await Promise.all(charts.map((chart, index) => {
      if (!chart.data) chart.replaceChildren();
      const figure = figures[index];
      return Plotly.react(chart, figure.data, figure.layout, options);
    }));
    connection.className = "connected";
    connection.textContent = `● MT5 CONNECTED | ${charts.length} Instruments | ${settings.timeframe}`;
    updated.textContent = "Last refreshed: " + timestamp;
  } catch (error) {
    connection.className = "error";
    connection.textContent = "● CONNECTION ERROR: " + error.message;
    updated.textContent = "Waiting for data…";
    for (const chart of charts) {
      if (window.Plotly) Plotly.purge(chart);
      chart.textContent = "Waiting for MT5 data";
    }
  } finally {
    setTimeout(refresh, Math.max(0, Number(settings.refresh) - (performance.now() - start)));
  }
}

refresh();
