const runBtn = document.getElementById('runBtn');
const randomBtn = document.getElementById('randomBtn');
const totalSpan = document.getElementById('total');
const avgSpan = document.getElementById('avg');
const orderSpan = document.getElementById('order');
const aiRecommendBtn = document.getElementById('aiRecommendBtn');

let chart = null;

randomBtn.addEventListener('click', async () => {
  const disk_size = parseInt(document.getElementById('disk_size').value) || 200;
  const n = 10;
  const resp = await fetch(`/random?n=${n}&disk_size=${disk_size}`);
  const data = await resp.json();
  document.getElementById('requests').value = data.requests.join(', ');
  document.getElementById('head').value = data.head;
});

runBtn.addEventListener('click', async () => {
  const algo = document.getElementById('algorithm').value;
  const direction = document.getElementById('direction').value;
  const disk_size = parseInt(document.getElementById('disk_size').value) || 200;
  const head = parseInt(document.getElementById('head').value) || 0;
  const reqText = document.getElementById('requests').value.trim();
  const reqs = reqText ? reqText.split(',').map(s => parseInt(s.trim())).filter(x => !Number.isNaN(x)) : [];

  const resp = await fetch('/run', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ requests: reqs, head, disk_size, algorithm: algo, direction })
  });
  const data = await resp.json();
  if (resp.status !== 200) {
    alert(data.error || 'Error');
    return;
  }

  totalSpan.textContent = data.total_movement;
  avgSpan.textContent = Number(data.average_seek).toFixed(2);
  orderSpan.textContent = data.order.join(', ');

  // chart: x axis = step (0=head, 1..n served requests), y = cylinder
  const labels = data.positions.map((_, i) => i);
  const values = data.positions;

  const ctx = document.getElementById('chart').getContext('2d');
  if (chart) chart.destroy();
  chart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [{
        label: 'Head position',
        data: values,
        fill: false,
        tension: 0.2,
        pointRadius: 4,
      }]
    },
    options: {
      scales: {
        x: { title: { display: true, text: 'Step (0 = initial head)' } },
        y: { title: { display: true, text: 'Cylinder' }, beginAtZero: true }
      }
    }
  });
});


// --- AI Recommend button handler (patch) ---
aiRecommendBtn.addEventListener('click', async () => {
  const reqs = document.getElementById('requests').value
                  .split(/[, ]+/).filter(Boolean).map(x => parseInt(x));
  const head = parseInt(document.getElementById('head').value) || 0;
  const disksize = parseInt(document.getElementById('disk_size').value) || 200;
  const direction = document.getElementById('direction').value || 'right';

  // NOTE: use the '-' route (matches Flask)
  const resp = await fetch('/ai-recommend', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ requests: reqs, head, disksize, direction })
  });

  const data = await resp.json();
  if (resp.status !== 200) {
      alert(data.error || "AI Recommendation failed.");
      console.error("AI recommend error:", data);
      return;
  }

  // backend returns keys like 'Predicted_Algorithm' (with underscore)
  document.getElementById('algorithm').value = data.Predicted_Algorithm || data.PredictedAlgorithm || '';
  // optionally display predicted seek / sequence if you have spans
  if (data.Predicted_Seek_Time !== undefined) {
      document.getElementById('total').textContent = data.Predicted_Seek_Time;
      document.getElementById('avg').textContent = (data.Predicted_Seek_Time / reqs.length).toFixed(2);
  }
  if (data.Predicted_Sequence) {
      document.getElementById('order').textContent = data.Predicted_Sequence.join(', ');
  }
    // document.getElementById('algorithm').value = data.PredictedAlgorithm;
    // console.log(data)
    // document.getElementById('total-span').textContent = data.PredictedSeekTime;
    // document.getElementById('avg-span').textContent = (data.PredictedSeekTime / reqs.length).toFixed(2);
    // document.getElementById('order-span').textContent = data.PredictedSequence.join(',');
});
