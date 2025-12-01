let localTasks = [];

function renderLocalTasks(){
  document.getElementById('localTasks').innerText = JSON.stringify(localTasks, null, 2);
}

document.getElementById('addTaskBtn').onclick = () => {
  const t = {
    id: String(localTasks.length),
    title: document.getElementById('title').value,
    due_date: document.getElementById('due_date').value || null,
    estimated_hours: Number(document.getElementById('estimated_hours').value || 0),
    importance: Number(document.getElementById('importance').value || 5),
    dependencies: (document.getElementById('dependencies').value || '').split(',').map(s=>s.trim()).filter(Boolean)
  };
  if(!t.title) { alert('Title required'); return; }
  localTasks.push(t);
  renderLocalTasks();
};
document.getElementById('clearBtn').onclick = () => { localTasks = []; renderLocalTasks(); };

async function callApi(path, body){
  try{
    const res = await fetch(path, {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify(body)
    });
    if(!res.ok){
      const txt = await res.text();
      document.getElementById('raw').innerText = 'Error: ' + txt;
      return null;
    }
    const j = await res.json();
    document.getElementById('raw').innerText = JSON.stringify(j, null, 2);
    return j;
  }catch(err){
    document.getElementById('raw').innerText = 'Network error: ' + err;
    return null;
  }
}

function colorClass(score){
  if(score >= 0.7) return 'task high';
  if(score >= 0.4) return 'task medium';
  return 'task low';
}

document.getElementById('analyzeBtn').onclick = async () => {
  let tasks = [];
  const jsontxt = document.getElementById('jsonbox').value.trim();
  if(jsontxt){
    try{ tasks = JSON.parse(jsontxt); tasks.forEach((t,i)=>{ if(!('id' in t)) t.id = String(i); }); }
    catch(e){ alert('Invalid JSON'); return; }
  } else {
    tasks = localTasks.slice();
  }
  if(tasks.length === 0){ alert('No tasks to analyze'); return; }
  const strategy = document.getElementById('strategy').value;
  const body = { tasks, strategy };
  const result = await callApi('/api/tasks/analyze/', body);
  if(!result) return;
  const out = result.results || [];
  const container = document.getElementById('results');
  container.innerHTML = '';
  out.forEach(item=>{
    const div = document.createElement('div');
    div.className = colorClass(item.score);
    div.innerHTML = `<strong>${item.title || '(no title)'}</strong> — score: ${item.score}
      <div>Due: ${item.due_date || '—'} | est: ${item.estimated_hours || '—'}h | importance: ${item.importance || '—'}</div>
      <div>components: ${JSON.stringify(item.components)}</div>
      <div>notes: ${item.notes.join('; ')}</div>`;
    container.appendChild(div);
  });
};

document.getElementById('suggestBtn').onclick = async () => {
  let tasks = [];
  const jsontxt = document.getElementById('jsonbox').value.trim();
  if(jsontxt){
    try{ tasks = JSON.parse(jsontxt); tasks.forEach((t,i)=>{ if(!('id' in t)) t.id = String(i); }); }
    catch(e){ alert('Invalid JSON'); return; }
  } else {
    tasks = localTasks.slice();
  }
  if(tasks.length === 0){ alert('No tasks'); return; }
  const strategy = document.getElementById('strategy').value;
  const body = { tasks, strategy };
  const result = await callApi('/api/tasks/suggest/', body);
  if(!result) return;
  const sug = result.suggestions || [];
  const container = document.getElementById('suggestions');
  container.innerHTML = '';
  sug.forEach(s=>{
    const div = document.createElement('div');
    div.className = colorClass(s.score);
    div.innerHTML = `<strong>${s.title}</strong> — score ${s.score}<br/>
      Due: ${s.due_date || '—'} | est: ${s.estimated_hours || '—'}h<br/>
      <small>${(s.explanation || []).join(' • ')}</small>`;
    container.appendChild(div);
  });
};

renderLocalTasks();
