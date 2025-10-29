const API_BASE = 'http://127.0.0.1:8000';

const sectorSelect = document.getElementById('sectorSelect');
const generateBtn = document.getElementById('generateBtn');
const pdfFrame = document.getElementById('pdfFrame');
const statusEl = document.getElementById('status');
const downloadLink = document.getElementById('downloadLink');

async function loadSectors(){
  try{
    const res = await fetch(`${API_BASE}/sectors`);
    if(!res.ok) throw new Error('Failed to load sectors');
    const sectors = await res.json();
    sectorSelect.innerHTML = '<option value="" disabled selected>Select a sector</option>' +
      sectors.map(s => `<option value="${encodeURIComponent(s)}">${s}</option>`).join('');
    statusEl.textContent = 'Sectors loaded.';
  }catch(err){
    console.error(err);
    // fallback list
    const fallback = ['Agriculture','Auto ancillary','Aviation','Building materials','Chemicals','Consumer durables','Diversified','Education & training','Energy','Engineering & capital goods','FMCG','Fertilizers','Financial services','Healthcare','Logistics','Media & entertainment','Metals','Miscellaneous','Packaging','Real estate','Retail','Services','Silver','Software services','Telecom','Textiles','Tourism & hospitality','Trading'];
    sectorSelect.innerHTML = '<option value="" disabled selected>Select a sector</option>' +
      fallback.map(s => `<option value="${encodeURIComponent(s)}">${s}</option>`).join('');
    statusEl.textContent = 'Could not load sectors from backend — using fallback.';
  }
}

async function fetchReport(){
  const raw = sectorSelect.value;
  if(!raw){ statusEl.textContent = 'Please select a sector first.'; return; }
  const sector = decodeURIComponent(raw);
  statusEl.textContent = `Generating report for ${sector}...`;
  generateBtn.disabled = true;

  try{
    const res = await fetch(`${API_BASE}/report?sector=${encodeURIComponent(sector)}`);
    if(!res.ok) throw new Error('Server error while generating report');
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    pdfFrame.src = url;
    downloadLink.href = url;
    downloadLink.download = `${sector.replace(/[^a-z0-9]/gi,'_')}_report.pdf`;
    statusEl.textContent = `Report ready for ${sector}.`;
  }catch(err){
    console.error(err);
    statusEl.textContent = 'Error generating report - see console.';
  }finally{
    generateBtn.disabled = false;
  }
}

generateBtn.addEventListener('click', fetchReport);
window.addEventListener('load', loadSectors);
