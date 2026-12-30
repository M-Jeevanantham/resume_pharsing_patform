import { ResumeReview } from './ResumeReview'
import { Brand } from '../../components/Brand'
import { Card } from '../../components/ui/card'
import { Button } from '../../components/ui/button'
import { Input } from '../../components/ui/input'
import { useEffect, useRef, useState } from 'react'
import { ResumeArt } from './ResumeArt'
import { Upload } from '../resume/Upload'
import { AdminDashboard } from '../admin/AdminDashboard'

type User = { authenticated: true; role: 'candidate'|'admin'; name: string; email?: string; csrf: string; remainingSeconds: number }
type Question = { id:number; question:string; options:string[] }
type Assessment = { id:string; questions:Question[]; answers:Record<string,string>; deadline:number; remainingSeconds:number; revision:number; violations:number; status:string }
const api='/api/v1'
const navigation = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming | undefined
const tabId = (navigation?.type==='reload' && sessionStorage.getItem('assessmentTab')) || crypto.randomUUID()
sessionStorage.setItem('assessmentTab',tabId)
const tabHeaders = {'X-Assessment-Tab':tabId}

async function enterAssessmentMode() {
  if (document.fullscreenEnabled && !document.fullscreenElement && window.self===window.top) {
    try { await document.documentElement.requestFullscreen() }
    catch { /* Browser permission is optional and never a violation. */ }
  }
}

function exitAssessmentMode() {
  if (document.fullscreenElement) void document.exitFullscreen().catch(()=>{})
}
const oauthMessages:Record<string,string>={
  setup:'Google sign-in is not configured yet. You can use manual registration or ask the administrator to configure OAuth.',
  cancelled:'Google sign-in was cancelled.',
  invalid:'The Google sign-in link is invalid or expired. Please try again.',
  failed:'Google sign-in could not be verified. Please try again.',
  busy:'The sign-in service is busy. Please try again shortly.',
}
export function Login() {
  const [user,setUser]=useState<User|null>(null)
  const [mode,setMode]=useState<'login'|'register'>('login')
  const [name,setName]=useState('')
  const [email,setEmail]=useState('')
  const [password,setPassword]=useState('')
  const [busy,setBusy]=useState(false)
  const [message,setMessage]=useState(()=>{
    const reason=new URLSearchParams(location.search).get('auth')
    if(reason) history.replaceState(null,'',location.pathname)
    return reason?oauthMessages[reason]||'Google sign-in failed. Please try again.':''
  })
  const [summary,setSummary]=useState<any>(null)
  const [assessment,setAssessment]=useState<Assessment|null>(null)
  const [warning,setWarning]=useState('')
  const [reason,setReason]=useState('')
  const [saveState,setSaveState]=useState('')
  const [remaining,setRemaining]=useState(0)
  const [saving,setSaving]=useState(false)
  const [rejected,setRejected]=useState(false)
  const [completed,setCompleted]=useState(false)
  const submitting=useRef(false)
  const assessmentRef=useRef<HTMLDivElement>(null)

  async function refresh() {
    try {
      const r=await fetch(`${api}/auth/me`,{cache:'no-store'})
      if(!r.ok){setUser(null);return}
      const u:User=await r.json(); setUser(u)
    } catch { setMessage('Cannot connect to the server. Check that the backend is running.') }
  }
  useEffect(()=>{void refresh()},[])
  useEffect(()=>{
    if(!user)return
    if(user.role==='candidate') void loadCandidate()
  },[user])
  async function loadCandidate(){
    try {
      const r=await fetch(`${api}/candidate/summary`)
      if(!r.ok)throw new Error()
      setSummary(await r.json())
      setMessage(previous=>previous==='Cannot load your application. Please retry.'?'':previous)
    } catch { setMessage('Cannot load your application. Please retry.') }
  }
  async function auth(){
    setBusy(true);setMessage('')
    try {
      const endpoint=mode==='register'?'register':'login'
      const payload=mode==='register'?{name,email,password,role:'candidate'}:{email,password}
      const r=await fetch(`${api}/auth/${endpoint}`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)})
      const d=await r.json()
      if(!r.ok)throw new Error(typeof d.detail==='string'?d.detail:'Check your details and retry.')
      setWarning('');setSaveState('');setRejected(false);setCompleted(false);setAssessment(null);setSummary(null)
      setPassword('')
      await refresh()
    } catch(e){setMessage(e instanceof Error?e.message:'Sign-in failed.')}
    finally{setBusy(false)}
  }
  async function logout(){
    if(!user)return
    setBusy(true)
    try {
      const r=await fetch(`${api}/auth/logout`,{method:'POST',headers:{'X-CSRF-Token':user.csrf}})
      if(r.status!==204)throw new Error('Sign out failed.')
      setUser(null);setSummary(null);setAssessment(null);setRejected(false);setCompleted(false);setMessage('')
    } catch(e){setMessage(e instanceof Error?e.message:'Sign out failed.')}
    finally{setBusy(false)}
  }
  async function startAssessment(){
    if(!user)return
    setBusy(true)
    await enterAssessmentMode()
    setMessage('Starting your assessment…')
    try {
      const r=await fetch(`${api}/assessments/start`,{method:'POST',headers:{...tabHeaders,'X-CSRF-Token':user.csrf}})
      const d=await r.json();if(!r.ok)throw new Error(d.detail||'Unable to start assessment.')
      if(d.status==='submitted'){if(d.violations>=3)setWarning('Final warning (3 of 3). Your assessment was submitted automatically.');setCompleted(true);setAssessment(null);setMessage('');return}
      setCompleted(false)
      setSummary((prev:any)=>({...prev,review:undefined,assessment:{status:'in_progress'}}))
      setAssessment(d);setRemaining(Math.ceil(d.remainingSeconds))
      setMessage('')
    }catch(e){exitAssessmentMode();setMessage(e instanceof Error?e.message:'Unable to start assessment.')}
    finally{setBusy(false)}
  }
  async function openAssessment(enter=true){
    setBusy(true)
    if (enter) await enterAssessmentMode()
    try {
      const response = await fetch(api + '/assessments/current',{headers:tabHeaders})
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Unable to resume. Please retry.')
      setMessage('')
      if (data.status === 'submitted') {
        if(data.violations>=3)setWarning('Final warning (3 of 3). Your assessment was submitted automatically.')
        setCompleted(true)
        setAssessment(null)
      } else {
        setAssessment(data)
        setRemaining(Math.ceil(data.remainingSeconds))
      }
    } catch(e) { exitAssessmentMode();setMessage(e instanceof Error?e.message:'Unable to resume. Please retry.') }
    finally { setBusy(false) }
  }
  async function answer(qid:number,choice:string){
    if (!user || !assessment || saving || busy) return
    setSaving(true)
    setSaveState('Saving...')
    const body = JSON.stringify({question_id:qid,option:choice,revision:assessment.revision})
    try {
      for (let attempt=0; attempt<2; attempt++) {
        const response = await fetch(api + '/assessments/answers', {
          method: 'PUT', signal:AbortSignal.timeout(5000),
          headers: {...tabHeaders,'Content-Type':'application/json','X-CSRF-Token':user.csrf}, body
        }).catch(()=>null)
        if (response?.ok) {
          const saved = await response.json()
          setAssessment(a=>a?.id===assessment.id?{...a,revision:saved.revision,answers:{...a.answers,[String(qid)]:choice}}:a)
          setSaveState('Saved')
          return
        }
        if (response?.status===409) {
          await openAssessment(false)
          setSaveState('Assessment refreshed. Check your last answer.')
          return
        }
        if ((response && response.status<500) || attempt===1 || remaining<=1) break
        setSaveState('Retrying...')
        await new Promise(resolve=>setTimeout(resolve,400))
      }
      setSaveState('Save failed. Select the option again.')
    } catch { setSaveState('Save failed. Select the option again.') }
    finally { setSaving(false) }
  }
  async function submit(){
    if(!user||submitting.current)return
    submitting.current=true
    setBusy(true)
    try {
      const r=await fetch(`${api}/assessments/submit`,{method:'POST',headers:{...tabHeaders,'X-CSRF-Token':user.csrf}})
      const d=await r.json()
      if(r.ok){setCompleted(true);setAssessment(null);setMessage('');void loadCandidate()}
      else setMessage(d.detail||'Submission failed.')
    } catch {
      setMessage('Unable to confirm submission. Please retry while your session is active.')
    } finally {
      submitting.current=false
      setBusy(false)
    }
  }
  useEffect(()=>{
    if(!assessment)return
    assessmentRef.current?.scrollIntoView({behavior:'smooth',block:'start'})
    const end=performance.now()+assessment.remainingSeconds*1000
    const tick=()=>{
      const seconds=Math.max(0,Math.ceil((end-performance.now())/1000))
      setRemaining(seconds)
      if(seconds===0)void submit()
    }
    tick()
    const timer=window.setInterval(tick,1000)
    return()=>window.clearInterval(timer)
  },[assessment?.id,assessment?.remainingSeconds])
  useEffect(()=>{
    if(!assessment || !user)return
    let active=true
    const reasons = {
      tab_switch:'You left the assessment tab.',
      context_menu:'Right-click is disabled.',
      copy_attempt:'Copying is disabled.',
      paste:'Pasting is disabled.',
    }
    let confirmed = assessment.violations
    const report=async(kind:keyof typeof reasons)=>{
      const body=JSON.stringify({kind,event_id:crypto.randomUUID()})
      for(let attempt=0;attempt<2 && active;attempt++){
        try {
          const response=await fetch(api+'/assessments/violations',{
            method:'POST',keepalive:true,headers:{...tabHeaders,'Content-Type':'application/json','X-CSRF-Token':user.csrf},
            body
          })
          if(!response.ok)throw new Error()
          const data=await response.json()
          if(!active)return
          if(data.submitted){
            active=false
            setWarning(data.violations>=3?'Final warning (3 of 3). '+reasons[kind]+' Your assessment was submitted automatically.':'')
            setCompleted(true)
            setAssessment(null)
            setMessage('')
            window.scrollTo(0,0)
            return
          }
          if(data.violations>confirmed){
            confirmed=data.violations
            setReason(reasons[kind])
            setAssessment(a=>a?{...a,violations:Math.max(a.violations,data.violations)}:a)
          }
          return
        } catch {
          if(attempt===0)await new Promise(resolve=>setTimeout(resolve,350))
          else if(active)setMessage('Could not confirm the warning count. Check your connection and resume the assessment.')
        }
      }
    }
    let hidden=document.hidden
    const visibility=()=>{
      if(document.hidden && !hidden)void report('tab_switch')
      hidden=document.hidden
    }
    const shortcuts=(event:KeyboardEvent)=>{
      if(!(event.ctrlKey || event.metaKey) || event.altKey)return
      const key=event.key.toLowerCase()
      if(key!=='c' && key!=='v')return
      // Prevent the default clipboard event so one keystroke generates one report.
      event.preventDefault()
      if(!event.repeat)void report(key==='c'?'copy_attempt':'paste')
    }
    const heartbeat=window.setInterval(async()=>{
      try {
        const response=await fetch(api+'/assessments/current',{headers:tabHeaders})
        if(!active)return
        if(response.status===423 || response.status===401){
          setAssessment(null)
          setMessage('Session unavailable. Close other assessment tabs and sign in again.')
          return
        }
        if(!response.ok)return
        const current=await response.json()
        if(!active)return
        if(current.status==='submitted'){
          if(current.violations>=3)setWarning('Final warning (3 of 3). Your assessment was submitted automatically.')
          setCompleted(true)
          setAssessment(null)
          window.scrollTo(0,0)
        }else if(current.violations>confirmed){
          confirmed=current.violations
          setReason('')
          setAssessment(a=>a?{...a,violations:current.violations}:a)
        }
      } catch { /* A disconnect is not an incident. The server deadline remains active. */ }
    },10000)
    const blocked=(event:Event)=>{
      event.preventDefault()
      const kind=event.type==='contextmenu'?'context_menu':event.type==='copy'?'copy_attempt':'paste'
      void report(kind)
    }
    const events=['contextmenu','copy','paste']
    document.addEventListener('visibilitychange',visibility)
    window.addEventListener('keydown',shortcuts)
    events.forEach(name=>window.addEventListener(name,blocked))
    return()=>{
      active=false
      window.clearInterval(heartbeat)
      window.removeEventListener('keydown',shortcuts)
      document.removeEventListener('visibilitychange',visibility)
      events.forEach(name=>window.removeEventListener(name,blocked))
    }
  },[assessment?.id,user?.csrf])
  useEffect(()=>{
    if (!assessment && !busy) exitAssessmentMode()
  },[assessment?.id,busy])
  const timeLabel=`${Math.floor(remaining/60).toString().padStart(2,'0')}:${(remaining%60).toString().padStart(2,'0')}`
  if (rejected) return <main className="mx-auto max-w-xl p-6">
    <Card className="rejection-screen" role="status">
      <h2>Thank you for your interest!</h2>
      <p>We appreciate the time you have taken to apply for this opportunity. We wish you all the best in your professional journey.</p>
      <Button variant="outline" onClick={()=>setRejected(false)}>Return to sign in</Button>
    </Card>
  </main>
  if (user?.role === 'admin') return <AdminDashboard csrf={user.csrf} name={user.name} email={user.email} onLogout={()=>void logout()} logoutError={message}/>
  const displayName = user?.name?.trim()
  const greeting = displayName && displayName.toLowerCase() !== 'google candidate'
    ? 'Hello, ' + displayName : 'Welcome'
  return <main className={user ? 'portal signed-in' : 'portal'}>
    <section className="story" aria-label="Recruitment portal">
      <Brand/>
      <ResumeArt/>
      <div className="caption"><p>Engineering recruitment</p><h2>AI Engineering <span>&amp;</span><br/>DevOps Engineering</h2></div>
    </section>
    <section className="entry"><div className="panel">
      {!user ? <>
        <p className="label">Candidate & recruiter portal</p><h1>{mode==='login'?'Welcome back':'Create account'}</h1>
        <p className="description">Sign in or create a candidate account to begin your resume assessment.</p>
        <form onSubmit={event=>{event.preventDefault();if(!busy)void auth()}}>
        {mode==='register'&&<label className="field">Full name<Input value={name} onChange={e=>setName(e.target.value)} autoComplete="name"/></label>}
        <label className="field">Email address<Input type="email" value={email} onChange={e=>setEmail(e.target.value)} autoComplete="email"/></label>
        <label className="field">Password<Input type="password" value={password} onChange={e=>setPassword(e.target.value)} autoComplete={mode==='register'?'new-password':'current-password'}/></label>
        <Button disabled={busy||!email||!password||(mode==='register'&&!name.trim())} type="submit">{busy?'Please wait…':mode==='register'?'Create candidate account':'Sign in'}</Button>
        </form>
        <div className="switch">{mode==='login'?"Don't have an account?":"Already registered?"} <Button variant="link" disabled={busy} className="text-button" onClick={()=>{setMode(mode==='login'?'register':'login');setMessage('')}}>{mode==='login'?'Register':'Sign in'}</Button></div>
        <div className="or">OR</div>
        <a className="google" href={`${api}/auth/google/login`}> <GoogleMark/> Continue with Google</a>
        <p className="hint">Candidate registration is open. Administrator accounts are provisioned securely by the system owner.</p>
      </>:<>
        <div className="topline"><div><p className="label">Candidate portal</p><h1 className="welcome">{greeting}</h1></div><Button variant="outline" className="logout" disabled={busy} onClick={()=>void logout()}>Sign out</Button></div>
        <>
          <p className="description">Your recruitment application and assessment status.</p>
          {warning&&<p className="exam-warning final" role="alert">{warning}</p>}
          {completed || summary?.status==='assessment_completed' ? <div className="completion-screen" role="status"><div className="completion-icon">✓</div><h2>Assessment Completed!</h2><p>Thank you! Your assessment has been successfully submitted. We appreciate your time and interest. Our recruitment team will review your application and get in touch regarding the next steps.</p></div> :
          assessment ? <div ref={assessmentRef} className="assessment assessment-page"><div className="assessment-head"><h2>Technical assessment</h2><strong>{timeLabel}</strong>
            {assessment.violations>0&&<div role="alert" className="exam-warning" key={assessment.violations}>
              <strong>Warning {assessment.violations} of 3</strong> {reason}
              <p>{assessment.violations===2?'One more violation will submit your assessment.':'The third warning automatically submits your assessment.'}</p>
            </div>}
            <span role="status" className="text-sm">{saveState}</span></div><p>20 questions · 15 minutes · Warnings: {assessment.violations}/3</p>
            {assessment.questions.map((q,i)=><article className="question" key={q.id}><strong>{i+1}. {q.question}</strong>{q.options.map((opt,j)=>{const letter='ABCD'[j];return <label className="option" key={letter}><input type="radio" disabled={busy||saving||remaining===0} name={`q${q.id}`} checked={assessment.answers[String(q.id)]===letter} onChange={()=>void answer(q.id,letter)}/>{letter}. {opt}</label>})}</article>)}
            <p role="status">{saving?'Saving answer…':Object.keys(assessment.answers).length+' of '+assessment.questions.length+' answered'}</p>
            <Button disabled={busy||saving} onClick={()=>void submit()}>{busy?'Submitting…':'Submit assessment'}</Button>
          </div> :
          !summary ? <div role="status">{message ? <Button onClick={()=>void loadCandidate()}>Retry</Button> : 'Loading application...'}</div> :
          summary.status==='no_application' ? <><Upload csrf={user.csrf} onComplete={async (status)=>{
            if(status==='not_eligible'){setUser(null);setEmail('');setName('');setSummary(null);setRejected(true);setMessage('');return}
            if(status==='eligible'){
              setRejected(false)
              await loadCandidate()
            }
          }}/>
          <p className="hint">Use a PDF with selectable text. If you qualify, review the instructions before starting the timer.</p></> :
          <div className="review-stack">
            {summary.review && !summary.assessment && <ResumeReview review={summary.review}/>}
            <Card className="instructions">
            <h2 className="text-xl font-semibold">Application eligible</h2>
            <p>{summary.roles.join(', ')}</p>
            <h3 className="font-semibold">Assessment instructions</h3>
            <p>One common assessment covers both roles. Choose one answer for each of 20 questions. Answers save automatically.</p>
            <p>You have 15 minutes from the moment you start. The timer continues if you leave or disconnect. Saved answers are submitted when time expires.</p>
            <div className="exam-rules"><strong>Three rules during the assessment</strong>
              <ul><li>No copying or pasting</li><li>No right-clicking</li><li>Stay on the assessment tab</li></ul>
              <p>Each violation adds one warning, including repeats. Warning 3 automatically submits your saved answers.</p>
            </div>
            {summary.assessment?.status==='in_progress'
              ? <Button disabled={busy} onClick={()=>void openAssessment()}>Resume assessment</Button>
              : <Button disabled={busy} onClick={()=>void startAssessment()}>Start 15-minute assessment</Button>}
          </Card></div>}
        </>
      </>}
      {message&&<p className="notice" role="alert">{message}</p>}
      <div className="privacy"><span>🔒</span><p>Your PDF is screened locally. Eligible applications and resumes are kept for recruitment review. If you do not qualify, the PDF and account are removed. A limited record with your name, email, skills, matching results and decision is kept for 30 days.</p></div>
    </div></section>
  </main>
}
function GoogleMark(){return <svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 0 1-2.2 3.32v2.76h3.57c2.09-1.92 3.27-4.75 3.27-8.09Z"/><path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.76c-.98.66-2.23 1.05-3.71 1.05-2.86 0-5.29-1.93-6.16-4.53H2.15v2.84A11 11 0 0 0 12 23Z"/><path fill="#FBBC05" d="M5.84 14.1a6.6 6.6 0 0 1 0-4.2V7.06H2.15a11 11 0 0 0 0 9.88Z"/><path fill="#EA4335" d="M12 5.37c1.62 0 3.06.56 4.21 1.64l3.15-3.15A10.55 10.55 0 0 0 12 1a11 11 0 0 0-9.85 6.06L5.84 9.9C6.71 7.3 9.14 5.37 12 5.37Z"/></svg>}
