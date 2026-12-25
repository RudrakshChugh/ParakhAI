import React, { useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'

const API = import.meta.env.VITE_API_URL || (location.hostname === 'localhost' || location.hostname === '127.0.0.1' ? 'http://127.0.0.1:8000' : '')
const samples = ['Kab se dard ho raha hai?', 'Dard pet mein kahan zyada hai?', 'Bukhar hai kya?', 'Chalne se dard badhta hai?']

function App() {
  const [sessionId, setSessionId] = useState('')
  const [caseId, setCaseId] = useState('case_001')
  const [messages, setMessages] = useState([])
  const [text, setText] = useState('')
  const [report, setReport] = useState(null)
  const [error, setError] = useState('')

  async function start() {
    setError('')
    try {
      const r = await fetch(`${API}/sessions`, { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({case_id:caseId}) })
      const data = await r.json()
      setSessionId(data.session_id)
      setMessages([{role:'patient', text:data.chief_complaint}])
      setReport(null)
    } catch { setError('Backend is not running. Start FastAPI first.') }
  }

  async function send(q = text) {
    if (!sessionId || !q.trim()) return
    setMessages(m => [...m, {role:'user', text:q}])
    setText('')
    const r = await fetch(`${API}/sessions/${sessionId}/messages`, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({text:q}) })
    const data = await r.json()
    setMessages(m => [...m, {role:'patient', text:data.patient_message, meta:`Allowed facts: ${data.allowed_fact_ids.join(', ') || 'none'} | Provider: ${data.provider}`}])
  }

  async function showReport() {
    const r = await fetch(`${API}/sessions/${sessionId}/report`)
    setReport(await r.json())
  }

  return <main>
    <h1>ParakhAI</h1>
    <p className="sub">Hinglish Virtual Patient Simulation and Evaluation Benchmark</p>
    <p className="note">Fictional training case only. Not for diagnosis or treatment.</p>
    <select value={caseId} onChange={e=>setCaseId(e.target.value)}><option value="case_001">Case 1 Abdominal pain</option><option value="case_002">Case 2 Chest discomfort</option><option value="case_003">Case 3 Fever cough</option><option value="case_004">Case 4 Headache</option><option value="case_005">Case 5 Thirst urination</option></select> <button onClick={start}>Start interview</button>
    {error && <p className="error">{error}</p>}
    <section className="chat">
      {messages.map((m,i)=><div key={i} className={m.role}><b>{m.role === 'user' ? 'You' : 'Patient'}:</b> {m.text}{m.meta && <small>{m.meta}</small>}</div>)}
    </section>
    <div className="samples">{samples.map(s=><button key={s} onClick={()=>send(s)}>{s}</button>)}</div>
    <div className="row"><input value={text} onChange={e=>setText(e.target.value)} placeholder="Ask in Hinglish, example: Bukhar hai kya?" /><button onClick={()=>send()}>Ask</button></div>
    <button onClick={showReport} disabled={!sessionId}>Show examiner report</button>
    {report && <section className="report"><h2>Coverage score: {report.coverage_score}</h2>{report.items.map(i=><p key={i.rubric_id}>{i.covered ? 'Covered' : 'Not asked'}: {i.topic}</p>)}</section>}
  </main>
}
createRoot(document.getElementById('root')).render(<App />)
