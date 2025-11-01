import { useState } from 'react'
import axios from 'axios'

export default function Home() {
  const [file, setFile] = useState(null)
  const [question, setQuestion] = useState('')
  const [chatAnswer, setChatAnswer] = useState('')
  const [status, setStatus] = useState('')

  const upload = async () => {
    if (!file) return alert('Select a PDF first')
    const fd = new FormData()
    fd.append('file', file)
    setStatus('Uploading...')
    try {
      const res = await axios.post('http://localhost:8000/ingest', fd, { headers: { 'Content-Type': 'multipart/form-data' } })
      setStatus('Ingested: ' + JSON.stringify(res.data.result))
    } catch (e) {
      setStatus('Error: ' + (e?.response?.data?.detail || e.message))
    }
  }

  const ask = async () => {
    if (!question) return
    setChatAnswer('Loading...')
    try {
      const res = await axios.post('http://localhost:8000/query', { question })
      setChatAnswer(res.data.answer)
    } catch (e) {
      setChatAnswer('Error: ' + (e?.response?.data?.detail || e.message))
    }
  }

  return (
    <div style={{maxWidth:800, margin:'40px auto', fontFamily:'sans-serif'}}>
      <h1>Gen AI Chat — PDF RAG</h1>
      <section style={{padding:16, border:'1px solid #eee', marginBottom:16}}>
        <h2>1) Upload PDF</h2>
        <input type="file" accept=".pdf" onChange={e=>setFile(e.target.files[0])} />
        <button onClick={upload} style={{marginLeft:8}}>Upload & Ingest</button>
        <div style={{marginTop:8}}>{status}</div>
      </section>

      <section style={{padding:16, border:'1px solid #eee'}}>
        <h2>2) Ask a question</h2>
        <input style={{width:'100%', padding:8}} value={question} onChange={e=>setQuestion(e.target.value)} placeholder="Ask something about the uploaded PDF" />
        <button onClick={ask} style={{marginTop:8}}>Ask</button>
        <div style={{marginTop:12, whiteSpace:'pre-wrap', background:'#fafafa', padding:12}}>{chatAnswer}</div>
      </section>
    </div>
  )
}
