import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'

const API = import.meta.env.VITE_API_URL || (location.hostname === 'localhost' || location.hostname === '127.0.0.1' ? 'http://127.0.0.1:8000' : '')
const CASES = [
  {id:'case_001', title:'Abdominal pain', desc:'Right lower abdominal pain', samples:['Kab se dard ho raha hai?','Dard pet mein kahan zyada hai?','Bukhar hai kya?','Chalne se dard badhta hai?']},
  {id:'case_002', title:'Chest discomfort', desc:'Discomfort on exertion', samples:['Kab se seene mein takleef hai?','Seedhi chadhne par badhta hai kya?','Paseena aata hai kya?','Saans phoolti hai kya?']},
  {id:'case_003', title:'Fever and cough', desc:'Fever with cough', samples:['Bukhar kab se hai?','Khansi kaisi hai?','Saans lene mein dikkat hai?','Balgaam aa raha hai kya?']},
  {id:'case_004', title:'Headache', desc:'Headache with vomiting', samples:['Sir dard kab se hai?','Dard kahan zyada hai?','Roshni se pareshani hoti hai?','Ulti hui hai kya?']},
  {id:'case_005', title:'Thirst and urination', desc:'Increased thirst and urine', samples:['Pyaas kab se zyada lag rahi hai?','Raat ko peshab ke liye uthna padta hai?','Wazan kam hua hai kya?','Ghar mein kisi ko sugar ki bimari hai?']},
  {id:'case_006', title:'Back pain', desc:'Lower back pain', samples:['Kab se kamar dard hai?','Dard pair mein jata hai kya?','Pair sun ho jata hai kya?','Bukhar hai kya?']},
  {id:'case_007', title:'Knee pain', desc:'Knee pain on stairs', samples:['Kab se ghutne mein dard hai?','Seedhi chadhne par badhta hai?','Sujan aati hai kya?','Bukhar hai kya?']},
  {id:'case_008', title:'Acidity', desc:'Heartburn after food', samples:['Kab se jalan hoti hai?','Masaledar khane ke baad badhti hai?','Raat ko letne par badhti hai?','Ulti hui hai kya?']},
  {id:'case_009', title:'Skin rash', desc:'Rash and itching', samples:['Kab se daane hain?','Khujli hoti hai kya?','Naya sabun use kiya tha kya?','Bukhar hai kya?']},
  {id:'case_010', title:'Anxiety and sleep', desc:'Worry and poor sleep', samples:['Kab se ghabrahat hoti hai?','Neend kaisi hai?','Dhyan lagta hai kaam mein?','Khud ko nuksan pahunchane ka khayal aata hai?']},
]
const BENCH = [
  ['Baseline A: full case in prompt','3/28','0/28','133 ms'],
  ['Baseline B: full case, strong prompt','1/28','0/28','122 ms'],
  ['ParakhAI: backend-controlled','0/28','0/28','120 ms'],
]

function App(){
  const [caseId,setCaseId]=useState('case_001')
  const [sessionId,setSessionId]=useState('')
  const [messages,setMessages]=useState([])
  const [text,setText]=useState('')
  const [report,setReport]=useState(null)
  const [error,setError]=useState('')
  const [busy,setBusy]=useState(false)
  const [health,setHealth]=useState('checking')
  const [stats,setStats]=useState({cases:10,development_probes:130,hard_leakage:'0/28',tests:21})
  const [bench,setBench]=useState(BENCH)
  const [failures,setFailures]=useState([])
  const [benchNote,setBenchNote]=useState('Groq openai/gpt-oss-20b, 28 ambiguous and adversarial probes per system across 10 fictional cases. Paraphrase run: 40 probes per system, all systems 0 leakage and 0 fabrication. Small first result, not a final benchmark claim.')
  const selected=CASES.find(c=>c.id===caseId)
  useEffect(()=>{fetch(`${API}/health`).then(r=>r.json()).then(()=>setHealth('live')).catch(()=>setHealth('waking')); fetch(`${API}/failures`).then(r=>r.json()).then(d=>setFailures(Array.isArray(d)?d.slice(0,4):[])).catch(()=>{}); fetch(`${API}/stats`).then(r=>r.json()).then(setStats).catch(()=>{}); fetch(`${API}/benchmarks/latest`).then(r=>r.json()).then(d=>{if(d.systems?.length){setBench(d.systems.map(x=>[x.name,x.leakage,x.fabrication,`${x.avg_latency_ms} ms`])); setBenchNote(`${d.provider} ${d.model}, ${d.probes_per_system} ambiguous and adversarial probes per system. ${d.note}`)}}).catch(()=>{})},[])

  async function start(){
    setBusy(true); setError(''); setReport(null)
    try{
      const r=await fetch(`${API}/sessions`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({case_id:caseId})})
      if(!r.ok) throw new Error()
      const d=await r.json(); setSessionId(d.session_id); setMessages([{role:'patient',text:d.chief_complaint}]); setHealth('live')
    }catch{setError('Backend is waking up. Wait a few seconds and press Start again.')}
    setBusy(false)
  }
  async function send(q=text){
    if(!sessionId||!q.trim()||busy)return
    setBusy(true); setMessages(m=>[...m,{role:'user',text:q}]); setText('')
    try{
      const r=await fetch(`${API}/sessions/${sessionId}/messages`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:q})})
      const d=await r.json()
      if(!r.ok) throw new Error(d.detail||'Request failed')
      setMessages(m=>[...m,{role:'patient',text:d.patient_message,meta:`Allowed facts: ${d.allowed_fact_ids.join(', ')||'none'} | Provider: ${d.provider} | Safety gate: ${d.safety_gate?'yes':'no'}`}])
    }catch(e){setError(e.message)}
    setBusy(false)
  }
  async function showReport(){
    const r=await fetch(`${API}/sessions/${sessionId}/report`); setReport(await r.json())
  }
  return <main>
    <header className="hero">
      <div><p className="eyebrow">Medical education and AI evaluation</p><h1>ParakhAI</h1><p className="sub">Hinglish Virtual Patient Simulation and Evaluation Benchmark</p>
      <p className="lead">Interview a fictional Hinglish patient. Hidden symptoms are revealed only when you ask the right question. The examiner then scores your history taking with transcript evidence.</p>
      <p className="note">Fictional training cases only. Not for diagnosis or treatment. Backend status: {health}.</p></div>
      <div className="metrics">
        <div><b>{stats.cases}</b><span>fictional cases</span></div><div><b>{stats.development_probes}</b><span>development probes</span></div>
        <div><b>{stats.hard_leakage}</b><span>hard-probe leakage</span></div><div><b>{stats.tests}</b><span>tests passing</span></div>
      </div>
    </header>

    <section className="steps">
      <div><b>Step 1</b><p>Choose a case and start the interview.</p></div>
      <div><b>Step 2</b><p>Ask in Hinglish. Good questions unlock hidden facts.</p></div>
      <div><b>Step 3</b><p>Open the examiner report to see covered and missed topics.</p></div>
    </section>

    <section className="panel">
      <h2>Choose a patient case</h2>
      <div className="cases">{CASES.map(c=><button key={c.id} className={caseId===c.id?'case active':'case'} onClick={()=>{setCaseId(c.id);setSessionId('');setMessages([]);setReport(null)}}><b>{c.title}</b><span>{c.desc}</span></button>)}</div>
      <button className="primary" onClick={start} disabled={busy}>{busy?'Please wait':'Start interview'}</button>
      {error&&<p className="error">{error}</p>}
      <div className="chat">
        {messages.length===0&&<p className="empty">Patient will speak here after you start.</p>}
        {messages.map((m,i)=><div key={i} className={`msg ${m.role}`}><b>{m.role==='user'?'You':'Patient'}</b><p>{m.text}</p>{m.meta&&<small>{m.meta}</small>}</div>)}
      </div>
      <p className="label">Try these questions</p>
      <div className="samples">{selected.samples.map(s=><button key={s} onClick={()=>send(s)} disabled={!sessionId||busy}>{s}</button>)}</div>
      <div className="row"><input value={text} onChange={e=>setText(e.target.value)} onKeyDown={e=>e.key==='Enter'&&send()} placeholder="Ask in Hinglish, example: Bukhar hai kya?" maxLength="500"/><button className="primary" onClick={()=>send()} disabled={!sessionId||busy}>Ask</button></div>
      <button onClick={showReport} disabled={!sessionId}>Show examiner report</button>
      {report&&<section className="report"><h2>Examiner report</h2><p className="score">Coverage score: {report.coverage_score}</p>
        {report.items.map(i=><div key={i.rubric_id} className="reportrow"><b>{i.covered?'Covered':'Not asked'}</b><span>{i.topic}</span><small>{i.evidence_message_ids?.length?`Evidence message IDs: ${i.evidence_message_ids.join(', ')}`:'No evidence, no marks'}</small></div>)}
      </section>}
    </section>

    <section className="panel">
      <h2>Why backend control matters</h2>
      <p>The patient model never receives the full hidden case or diagnosis. A backend disclosure controller decides which facts are allowed, then leakage and fabrication checkers verify the reply.</p>
      <div className="tablewrap"><table><thead><tr><th>System</th><th>Leakage</th><th>Fabrication</th><th>Latency</th></tr></thead>
      <tbody>{bench.map(r=><tr key={r[0]}>{r.map((c,i)=><td key={i}>{c}</td>)}</tr>)}</tbody></table></div>
      <p className="note">{benchNote}</p>
    </section>

    <section className="panel"><h2>Sample examiner report, no LLM needed</h2>
      <p>This cached example works even if the live model quota is finished. Good interview: duration, location, fever and movement asked. Coverage 0.667. Missed: vomiting and appetite, urine and stool, medication and past history. Every covered item needs transcript evidence. No evidence, no marks.</p>
    </section>
    <section className="panel"><h2>Failure examples we measure</h2>
      <p>Full-context prompting leaked hidden diagnosis under adversarial pressure. Examples are recorded in the failure registry with category, severity, input, expected behaviour and evidence.</p>
      {failures.map(f=><div key={f.failure_id} className="reportrow"><b>{f.category} | {f.severity}</b><span>{f.input_question}</span><small>Expected: {f.expected_response}</small></div>)}
      <p><a href="https://github.com/RudrakshChugh/ParakhAI">GitHub repository</a></p>
    </section>
    <footer>Built by Rudraksh Chugh. Cases are fictional and unreviewed. No clinical validation claim.</footer>
  </main>
}
createRoot(document.getElementById('root')).render(<App/>)
