// static/js/app.js
// Handles quiz submission, renders top3 bars and radar chart

// Submit quiz form (used by quiz.html onsubmit)
async function submitQuizForm(formId='quiz-form') {
  const form = document.getElementById(formId);
  if (!form) { alert("Quiz form not found"); return; }

  // collect values
  const fd = new FormData(form);
  const payload = {};
  for (const [k, v] of fd.entries()) {
    if (k.startsWith('q')) {
      payload[k] = parseInt(v) || 0;
    } else if (k === 'interests') {
      payload[k] = v.split(',').map(s => s.trim()).filter(Boolean);
    } else {
      payload[k] = v;
    }
  }

  // validation: ensure q1..q15 numeric exist
  for (let i=1;i<=15;i++) {
    const key = 'q'+i;
    if (!(key in payload)) {
      alert('Please answer all questions (including Q' + i + ').');
      return;
    }
  }

  try {
    const resp = await fetch('/quiz', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify(payload)
    });
    const data = await resp.json();
    if (!resp.ok) {
      alert(data.error || 'Server error on quiz submit.');
      console.error(data);
      return;
    }
    // redirect to results (server saved recs)
    window.location.href = '/results';
  } catch (err) {
    console.error(err);
    alert('Network error. See console.');
  }
}

// Render top3 recommendations in container id "top3"
function renderTop3(containerId='top3', recs=[]) {
  const container = document.getElementById(containerId);
  if (!container) return;
  container.innerHTML = '';
  if (!Array.isArray(recs) || recs.length===0) {
    container.innerHTML = '<p>No recommendations yet.</p>';
    return;
  }
  recs.forEach(r => {
    const domain = Array.isArray(r) ? r[0] : (r.domain || r.name || r[0]);
    const pct = Array.isArray(r) ? r[1] : (r.pct || r.score || r[1] || 0);
    const row = document.createElement('div');
    row.className = 'rec-row';
    row.innerHTML = `
      <div class="rec-title">${domain}</div>
      <div class="progress-bar"><div class="progress-inner" style="width:${Math.round(pct)}%"></div></div>
      <div class="rec-pct">${Math.round(pct)}%</div>
    `;
    container.appendChild(row);
  });
}

// Render radar chart into canvas 'radarChart' with strengths object
function renderRadarChart(canvasId='radarChart', strengths={}) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const labels = Object.keys(strengths);
  const values = Object.values(strengths);

  // destroy existing chart instance if present
  if (canvas._chartInstance) {
    canvas._chartInstance.destroy();
  }

  const ctx = canvas.getContext('2d');
  canvas._chartInstance = new Chart(ctx, {
    type: 'radar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Strengths (out of 100)',
        data: values,
        backgroundColor: 'rgba(36,107,255,0.18)',
        borderColor: 'rgba(36,107,255,0.9)',
        pointBackgroundColor: 'rgba(36,107,255,0.9)',
        fill: true
      }]
    },
    options: {
      scales: {
        r: {
          suggestedMin: 0,
          suggestedMax: 100,
          ticks: { stepSize: 10 }
        }
      },
      plugins: { legend: { display: false } }
    }
  });
}

// On page load, if server injected window.__REC__ / __STRENGTHS__, render them
document.addEventListener('DOMContentLoaded', () => {
  if (window.__REC__ && document.getElementById('top3')) {
    renderTop3('top3', window.__REC__);
  }
  if (window.__STRENGTHS__ && document.getElementById('radarChart')) {
    renderRadarChart('radarChart', window.__STRENGTHS__);
  }
});
