const $ = (s)=>document.querySelector(s);
const form = $('#searchForm');
const resultsCard = $('#resultsCard');
const resultsDiv = $('#results');
const summary = $('#summary');
const themeToggle = $('#themeToggle');

const setTheme = (mode)=>{ document.body.classList.toggle('light', mode==='light'); localStorage.setItem('theme', mode); themeToggle.textContent = mode==='light' ? '🌙' : '☀️'; };
setTheme(localStorage.getItem('theme') || 'light');
themeToggle.addEventListener('click', ()=> setTheme(document.body.classList.contains('light') ? 'dark' : 'light'));

form.addEventListener('submit', async (e)=>{
  e.preventDefault();
  resultsDiv.innerHTML = 'Chargement...';
  resultsCard.hidden = false;
  const q = $('#q').value.trim();
  const condition = $('#condition').value;
  const postal = $('#postal').value.trim();
  const radius = $('#radius').value || '100';
  const country = $('#country').value || 'CH';

  const params = new URLSearchParams({ q, condition, country, radius_km: radius });
  if (postal) params.set('postal', postal);

  try {
    const resp = await fetch(`/api/find?${params.toString()}`);
    if (!resp.ok) throw new Error('Erreur serveur');
    const data = await resp.json();

    summary.innerHTML = `<strong>${data.count}</strong> offre(s) pour <strong>${data.query}</strong> – ${condition} ${postal ? `près de ${postal}` : ''}`;

    if (!data.offers || !data.offers.length) {
      resultsDiv.innerHTML = 'Aucune offre trouvée.';
      return;
    }

    resultsDiv.innerHTML = '';
    data.offers.forEach(o => {
      const item = document.createElement('div');
      item.className = 'item';
      item.innerHTML = `
        <div>
          <div><strong>${o.title}</strong> <span class="meta">• ${o.source}${o.distance_km ? ` • ${o.distance_km} km` : ''}</span></div>
          <div class="meta">${(o.condition || '').toUpperCase()} ${o.currency ? '• ' + o.currency : ''}</div>
        </div>
        <div>
          <div class="price">${o.price} ${o.currency || ''}</div>
          <a href="${o.url}" target="_blank">Voir l’offre →</a>
        </div>
      `;
      resultsDiv.appendChild(item);
    });
  } catch (err) {
    resultsDiv.textContent = 'Erreur : ' + err.message;
  }
});
