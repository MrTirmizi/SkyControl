let timer = null;
const $ = id => document.getElementById(id);
async function api(path, body={}) {
  const res = await fetch(path, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || 'Something went wrong');
  return data;
}
function toast(message){const el=$('toast');el.textContent=message;el.classList.add('show');setTimeout(()=>el.classList.remove('show'),2600)}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function render(d){
  $('clock').textContent=`T+${String(d.clock).padStart(3,'0')}`;
  for(const k of ['total','waiting','landed','emergencies']) $(k).textContent=d.stats[k];
  $('flightCount').textContent=`${d.flights.length} FLIGHTS`;
  const r=d.runway; $('runwayBadge').textContent=r.available?'AVAILABLE':'OCCUPIED'; $('runwayBadge').className='status-badge '+(r.available?'free':'busy');
  $('runwayFlight').textContent=r.flight||'None'; $('runwayOperation').textContent=r.operation||'Standby'; $('runwayRemaining').textContent=r.available?'—':`${r.remaining} min`;
  $('plane').style.opacity=r.available?'.25':'1';
  $('flightRows').innerHTML=d.flights.length?d.flights.map(f=>{
    const action=f.status==='Waiting'?`<button class="mini-btn" data-emergency="${esc(f.id)}">Escalate</button>`:'—';
    return `<tr><td>${esc(f.id)}</td><td class="fuel-cell">${f.fuel} min</td><td><span class="pill ${f.priority.toLowerCase()}">${f.priority.replace('_',' ')}</span></td><td class="status-text">${esc(f.status)}</td><td>${action}</td></tr>`;
  }).join(''):'<tr><td colspan="5" class="empty">No flights registered yet.</td></tr>';
  $('eventLog').innerHTML=d.log.length?d.log.slice().reverse().map(line=>{const m=line.match(/^\[(.*?)\] (.*)$/);const msg=m?m[2]:line;return `<div class="event ${/EMERGENCY|FUEL|critical|diverted/i.test(msg)?'alert':''}"><span class="time">${esc(m?m[1]:'')}</span>${esc(msg)}</div>`}).join(''):'<div class="empty">Simulation events will appear here.</div>';
}
async function refresh(){const r=await fetch('/api/state');render(await r.json())}
async function advance(){try{render(await api('/api/tick'))}catch(e){toast(e.message)}}
$('tickBtn').addEventListener('click',advance);
$('autoBtn').addEventListener('click',()=>{if(timer){clearInterval(timer);timer=null;$('autoBtn').textContent='Start auto-run';$('tickBtn').disabled=false}else{$('autoBtn').textContent='Pause auto-run';$('tickBtn').disabled=true;timer=setInterval(advance,Number($('speed').value))}});
$('speed').addEventListener('change',()=>{if(timer){clearInterval(timer);timer=setInterval(advance,Number($('speed').value))}});
$('resetBtn').addEventListener('click',async()=>{if(timer){clearInterval(timer);timer=null;$('autoBtn').textContent='Start auto-run';$('tickBtn').disabled=false}try{render(await api('/api/reset'));toast('Simulation reset to its demo scenario.')}catch(e){toast(e.message)}});
$('flightForm').addEventListener('submit',async e=>{e.preventDefault();try{const d=await api('/api/flight',{flight_id:$('flightId').value,fuel:$('fuel').value,priority:$('priority').value});render(d);$('flightForm').reset();$('fuel').value=45;toast('Incoming flight registered.')}catch(err){toast(err.message)}});
$('flightRows').addEventListener('click',async e=>{const id=e.target.dataset.emergency;if(!id)return;const kind=prompt(`Upgrade ${id} to which emergency? Enter MEDICAL, LOW_FUEL, or VIP:`, 'MEDICAL');if(!kind)return;try{render(await api('/api/emergency',{flight_id:id,kind:kind.trim().toUpperCase()}));toast(`${id} priority updated.`)}catch(err){toast(err.message)}});
refresh();
