import { Brand } from '../../components/Brand'
import { Badge } from '../../components/ui/badge'
import { Table } from '../../components/ui/table'
import { Card } from '../../components/ui/card'
import { Button } from '../../components/ui/button'
import { Input } from '../../components/ui/input'
import { useEffect, useRef, useState } from 'react'

type Section = 'overview'|'candidates'|'eligible'|'rejected'|'results'|'proctoring'

export function AdminDashboard({csrf,name,email,onLogout,logoutError}:{csrf:string;name:string;email?:string;onLogout:()=>void;logoutError:string}) {
  const [section,setSection]=useState<Section>('overview')
  const [dashboard,setDashboard]=useState<any>(null)
  const [items,setItems]=useState<any[]>([])
  const [search,setSearch]=useState('')
  const [loading,setLoading]=useState(true)
  const [error,setError]=useState('')
  const [detail,setDetail]=useState<any>(null)
  const [page,setPage]=useState(1)
  const [total,setTotal]=useState(0)

  const dialog = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    if (detail) dialog.current?.showModal()
  }, [detail])

  async function get(path:string){
    const response=await fetch(`/api/v1${path}`,{headers:{'X-CSRF-Token':csrf}})
    const data=await response.json()
    if(!response.ok) throw new Error(data.detail||'Unable to load this data.')
    return data
  }

  useEffect(()=>{
    let active = true
    setLoading(true);setError('')
    const endpoint={
      overview:'/admin/dashboard',
      candidates:`/admin/candidates?search=${encodeURIComponent(search)}&page=${page}`,
      eligible:`/admin/candidates?eligibility=eligible&search=${encodeURIComponent(search)}&page=${page}`,
      rejected:`/admin/rejected-candidates?search=${encodeURIComponent(search)}&page=${page}`,
      results:`/admin/assessment-results?page=${page}`,
      proctoring:'/admin/proctoring-reports',
    }[section]
    get(endpoint).then(data=>{
      if (!active) return
      if(section==='overview')setDashboard(data)
      else {setItems(data.items||[]);setTotal(data.total||data.items?.length||0)}
    }).catch(e=>active && setError(e instanceof Error?e.message:'Unable to load dashboard.')).finally(()=>{if (active) setLoading(false)})
    return () => { active = false }
  },[section,search,page])

  async function openDetail(candidate:any){
    try {
      const isRejected=section==='rejected'
      const data=await get(isRejected?`/admin/rejected-candidates/${candidate.id}`:`/admin/candidates/${candidate.applicant_id}/detail`)
      setDetail({...data,rejected:isRejected})
    } catch(e){setError(e instanceof Error?e.message:'Unable to open candidate details.')}
  }

  const nav:Array<[Section,string]>=[
    ['overview','Overview'],['candidates','All Candidates'],['eligible','Eligible Candidates'],
    ['rejected','Rejected Candidates'],['results','Assessment Results'],['proctoring','Proctoring Reports'],
  ]

  const links = nav.map(([key,label],index) => {
    const paths = [
      'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
      'M15 21v-2a5 5 0 0 0-5-5H7a5 5 0 0 0-5 5v2 M12 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0 M16 4q6 4 0 7 M18 15q4 1 4 6',
      'M14 20a6 6 0 0 0-12 0 M12 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0 M15 11l2 2 5-5',
      'M14 20a6 6 0 0 0-12 0 M12 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0 M16 8l6 6 M22 8l-6 6',
      'M4 3v17h17 M9 15v-5 M14 15V5 M19 15v-3',
      'M12 2L3 6v5q0 7 9 11 9-4 9-11V6z M12 8v4 M12 16h.01',
    ]
    return <Button variant="ghost" aria-current={section===key?'page':undefined} key={key}
      onClick={()=>{setSection(key);setSearch('');setPage(1);setDetail(null)}}>
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[index]}/></svg>
      {label}
    </Button>
  })
  const stats = dashboard?.statistics
  const skills = Object.entries<number>(dashboard?.skill_distribution ?? {})
  const highest = Math.max(1,...skills.map(([,n])=>n))
  const completed = stats?.completed_assessments ?? 0
  const pending = stats?.pending_assessments ?? 0
  const completion = completed + pending ? Math.round(100 * completed / (completed + pending)) : 0

  return <div className="admin-shell">
    <aside className="admin-sidebar">
      <Brand/>
      <nav aria-label="Administrator navigation">
        {links}
      </nav>
      <div className="admin-profile"><div className="avatar">{name.charAt(0).toUpperCase()}
        </div><div><strong>{name}</strong><small>{email||'Administrator'}</small></div><Button onClick={onLogout}>Logout</Button></div>
    </aside>
    <main className="admin-main">
      {logoutError&&<p className="notice" role="alert">{logoutError}</p>}
      <header className="admin-header"><div><p className="label">Recruitment workspace</p><h1>{nav.find(([key])=>key===section)?.[1]}</h1></div></header>
        {(['candidates','eligible','rejected'] as Section[]).includes(section)&&<div className="table-tools"><Input aria-label="Search candidates" value={search} onChange={e=>{setSearch(e.target.value);setPage(1)}} placeholder="Search candidate name or email"/><Button variant="outline" onClick={()=>setSearch('')}>Clear</Button></div>}
      {loading&&<div className="dashboard-state">Loading recruitment data…</div>}
      {error&&<div className="dashboard-state error" role="alert">{error}</div>}
      {!loading&&!error&&section==='overview'&&dashboard&&<>
        <div className="metric-grid">
          {Object.entries({
            total_candidates: 'Total Candidates', uploads: 'Resumes Uploaded',
            accepted: 'Accepted Candidates', rejected: 'Rejected Candidates'
          }).map(([key,label])=><Card className="metric-card" key={key}>
            <small>{label}</small><strong>{dashboard.statistics[key]}</strong>
          </Card>)}
        </div>
        <p className="metric-note">Total candidates includes completed assessments and final rejections. Pending assessments are excluded.</p>
        <div className="insight-grid">
          <Card>
            <h2>Assessment progress</h2>
            <div className="completion-summary">
              <div className="completion-ring" style={{background:`conic-gradient(var(--color-primary) ${completion}%, var(--color-muted) 0)`}}>
                <strong>{completed+pending ? completion+'%' : '—'}</strong>
              </div>
              <div><p><b>{completed}</b> completed</p><p><b>{pending}</b> pending</p>
                <Button variant="link" onClick={()=>setSection('results')}>View results &rarr;</Button>
              </div>
            </div>
          </Card>
          <Card><h2>Accepted by role</h2><ul>
            {Object.entries(dashboard.role_breakdown ?? {}).map(([role,count])=>
              <li key={role}>{role}<Badge>{String(count)}</Badge></li>)}
          </ul></Card>
          <Card><h2>Recent candidate activity</h2>{dashboard.recent_activity.length?<ul>{dashboard.recent_activity.map((row:any,i:number)=>
            <li key={i}><strong>{row.name}</strong><Badge>{row.status?.replaceAll('_',' ')}</Badge>
              <small>{row.application_date?.slice(0,10)}</small></li>)}</ul>:<p className="empty">No recent activity.</p>}</Card>
          <Card><h2>Skills in resumes</h2>{skills.length ? <div className="skill-bars">{skills.map(([skill,count])=>
            <div key={skill}><span>{skill}</span><div><i style={{width:`${100*count/highest}%`}}/></div><strong>{count}</strong></div>)}</div>
            : <p className="empty">Skills appear here after the first eligible resume.</p>}</Card>
        </div>
      </>}
      {!loading&&!error&&section!== 'overview'&&<>

        {section==='candidates'&&<CandidatesTable items={items} onDetail={openDetail}/>}
        {section==='eligible'&&<EligibleTable items={items} onDetail={openDetail}/>}
        {section==='rejected'&&<RejectedTable items={items} onDetail={openDetail}/>}
        {section==='results'&&<ResultsTable items={items}/>}
        {section==='proctoring'&&<ProctoringTable items={items}/>}
        {!items.length&&!loading&&<div className="dashboard-state">No records match this view.</div>}
        {section!== 'proctoring'&&total>20&&<div className="pagination"><Button disabled={page<=1} onClick={()=>setPage(p=>p-1)}>Previous</Button><span>Page {page}</span><Button disabled={page*20>=total} onClick={()=>setPage(p=>p+1)}>Next</Button></div>}
      </>}
    </main>
    {detail&&<dialog ref={dialog} className="detail-backdrop" aria-label="Candidate details" onClose={()=>setDetail(null)} onClick={()=>setDetail(null)}><aside className="detail-panel" onClick={e=>e.stopPropagation()}><Button variant="outline" className="detail-close" onClick={()=>dialog.current?.close()}>Close</Button>
      {detail.rejected?<><p className="detail-kicker">Rejected record</p><h2>{detail.candidate_name}</h2><p>{detail.candidate_email}</p><dl><dt>AI match</dt><dd>{detail.ai_match_percentage}%</dd><dt>DevOps match</dt><dd>{detail.devops_match_percentage}%</dd><dt>Identified skills</dt><dd>{detail.identified_skills.join(', ')||'None recorded'}</dd><dt>Rejection reason</dt><dd>{detail.rejection_reason}</dd><dt>Rejected</dt><dd>{detail.rejected_at}</dd><dt>Expires</dt><dd>{detail.expires_at}</dd></dl></>:
      <><p className="detail-kicker">Candidate detail</p><h2>{detail.display_name}</h2><p>{detail.email}</p><dl><dt>Application date</dt><dd>{detail.application_date}</dd><dt>AI Engineering</dt><dd>{Number(detail.ai_score).toFixed(1)}%</dd><dt>DevOps Engineering</dt><dd>{Number(detail.devops_score).toFixed(1)}%</dd><dt>Eligibility status</dt><dd>{detail.status}</dd><dt>Assessment</dt><dd>{detail.assessment_status||'Pending'}</dd><dt>Violations</dt><dd>{detail.violations??0}</dd><dt>Submission reason</dt><dd>{detail.submission_reason||'Not submitted'}</dd><dt>Score</dt><dd>{detail.score===null||detail.score===undefined?'Pending':`${detail.score}/20`}</dd><dt>Extracted skills</dt><dd>{detail.extracted_skills.join(', ')||'None recorded'}</dd></dl><ApplicationReview detail={detail}/>{detail.resume_available&&<a className="resume-link" href={`/api/v1/admin/candidates/${detail.applicant_id}/resume`} target="_blank" rel="noreferrer">View resume</a>}</>}
    </aside></dialog>}
  </div>
}

function CandidatesTable({items,onDetail}:{items:any[];onDetail:(item:any)=>void}){return <Table><thead><tr><th>Candidate Name</th><th>Email</th><th>AI Match</th><th>DevOps Match</th><th>Eligibility</th><th>Assessment</th><th>Score</th><th>Application Date</th><th>Actions</th></tr></thead><tbody>{items.map(row=><tr key={row.applicant_id}><td>{row.display_name}</td><td>{row.email}</td><td>{Number(row.ai_score).toFixed(1)}%</td><td>{Number(row.devops_score).toFixed(1)}%</td><td><Badge>Eligible</Badge></td><td>{row.assessment_status||'Pending'}</td><td>{row.score===null||row.score===undefined?'—':`${row.score}/20`}</td><td>{row.application_date?.slice(0,10)}</td><td><Button variant="outline" className="table-action" onClick={()=>onDetail(row)}>View</Button></td></tr>)}</tbody></Table>}
function EligibleTable({items,onDetail}:{items:any[];onDetail:(item:any)=>void}){return <Table><thead><tr><th>Name</th><th>Email</th><th>AI Match</th><th>DevOps Match</th><th>Status</th><th>Score</th><th>Violations</th><th>Actions</th></tr></thead><tbody>{items.map(row=><tr key={row.applicant_id}><td>{row.display_name}</td><td>{row.email}</td><td>{Number(row.ai_score).toFixed(1)}%</td><td>{Number(row.devops_score).toFixed(1)}%</td><td>{row.assessment_status?.replaceAll('_',' ')||row.status}</td><td>{row.score===null||row.score===undefined?'—':`${row.score}/20`}</td><td>{row.violations??0}</td><td><Button variant="outline" className="table-action" onClick={()=>onDetail(row)}>View</Button></td></tr>)}</tbody></Table>}
function RejectedTable({items,onDetail}:{items:any[];onDetail:(item:any)=>void}){return <Table><thead><tr><th>Candidate Name</th><th>Email</th><th>Skills</th><th>AI Match</th><th>DevOps Match</th><th>Rejected</th><th>Expires</th><th>Actions</th></tr></thead><tbody>{items.map(row=><tr key={row.id}><td>{row.candidate_name}</td><td>{row.candidate_email}</td><td>{row.identified_skills.slice(0,5).join(', ')}</td><td>{Number(row.ai_match_percentage).toFixed(1)}%</td><td>{Number(row.devops_match_percentage).toFixed(1)}%</td><td>{row.rejected_at?.slice(0,10)}</td><td>{row.expires_at?.slice(0,10)}</td><td><Button variant="outline" className="table-action" onClick={()=>onDetail(row)}>View</Button></td></tr>)}</tbody></Table>}
function ResultsTable({items}:{items:any[]}){return <Table><thead><tr><th>Candidate</th><th>Email</th><th>Score</th><th>Percentage</th><th>Correct</th><th>Incorrect</th><th>Start</th><th>Completion</th><th>Duration</th><th>Status</th></tr></thead><tbody>{items.map(row=><tr key={row.assessment_id}><td>{row.display_name}</td><td>{row.email}</td><td>{row.score}/20</td><td>{row.percentage}%</td><td>{row.correct_answers}</td><td>{row.incorrect_answers}</td><td>{row.started_at?new Date(row.started_at*1000).toLocaleString():''}</td><td>{row.submitted_at?new Date(row.submitted_at*1000).toLocaleString():''}</td><td>{row.duration_seconds?`${Math.round(row.duration_seconds/60)} min`:''}</td><td>{row.status}</td></tr>)}</tbody></Table>}
function ProctoringTable({items}:{items:any[]}){return <Table><thead><tr><th>Candidate</th><th>Assessment ID</th><th>Violations</th><th>Violation Status</th><th>Submission Reason</th><th>Assessment Status</th></tr></thead><tbody>{items.map(row=><tr key={row.assessment_id}><td>{row.display_name}</td><td>{row.assessment_id}</td><td>{row.violations}</td><td>{row.violation_status.replaceAll('_',' ')}</td><td>{row.submission_reason||'—'}</td><td>{row.status}</td></tr>)}</tbody></Table>}

type Group = { weight:number; earned:number; possible:number; matched:string[]; missing:string[]; uncertain:string[] }
type Incident = { sequence:number; kind:string; occurred_at:string; action:string }
type Review = { question:string; options:string[]; answer:string|null; correct:string; marks:number; version?:string }

function ApplicationReview({detail}:{detail:any}) {
  const fields = detail.extracted ?? {}
  const matching = fields.matching
  const format = (list?:string[]) => list?.length ? list.join(', ') : 'None recorded'
  const choice = (question:Review, key:string|null) => key
    ? key + '. ' + question.options['ABCD'.indexOf(key)] : 'Unanswered'
  return <section className="review">
    <details>
      <summary>Resume details</summary>
      <dl>
        <dt>Name on resume</dt><dd>{fields.name || 'Unavailable'}</dd>
        <dt>Email on resume</dt><dd>{fields.email || 'Unavailable'}</dd>
        <dt>Phone</dt><dd>{fields.phone || 'Unavailable'}</dd>
        <dt>Links</dt><dd>{format(fields.links)}</dd>
        <dt>Experience</dt><dd>{format(fields.experience)}</dd>
        <dt>Education</dt><dd>{format(fields.education)}</dd>
        <dt>Certifications</dt><dd>{format(fields.certifications)}</dd>
        <dt>Achievements</dt><dd>{format(fields.achievements)}</dd>
      </dl>
    </details>
    <details>
      <summary>Matching evidence</summary>
      {!matching ? <p>Breakdown unavailable for this application.</p> : <>
        <p>{matching.version} / {matching.profiles} / Dictionary {matching.dictionary}</p>
        <p>Recognized terms: {format(Object.values(matching.aliases))}</p>
        <p>Uncertain: {format(matching.uncertain)}</p>
        {['AI Engineering','DevOps Engineering'].map(role=><section key={role}>
          <h3>{role} ({matching[role].lower}% to {matching[role].upper}%)</h3>
          {Object.entries(matching[role].groups as Record<string,Group>).map(([name,group])=>
            <article key={name}>
              <strong>{name.replaceAll('_',' ')} ({group.earned}/{group.weight})</strong>
              <p>Matched: {format(group.matched)}</p>
              <p>Missing: {format(group.missing)}</p>
              <p>Uncertain: {format(group.uncertain)}</p>
            </article>)}
        </section>)}
      </>}
    </details>
    <details>
      <summary>Warning history</summary>
      {detail.incidents?.length ? detail.incidents.map((item:Incident)=>
        <article key={item.sequence}>
          <strong>{item.sequence}. {item.kind.replaceAll('_',' ')}</strong>
          <p>{item.occurred_at} / {item.action}</p>
        </article>) : <p>{detail.violations?'Individual events unavailable.':'No warnings recorded.'}</p>}
    </details>
    <details>
      <summary>Assessment review</summary>
      {detail.review?.length ? <>
        <p>{detail.score_percentage}% in {detail.duration_seconds} seconds</p>
        <p>Question bank {detail.review[0].version || 'version unavailable'}</p>
        {detail.review.map((q:Review,i:number)=><article key={i}>
          <strong>{i+1}. {q.question}</strong>
          <p>Selected: {choice(q,q.answer)}</p>
          <p>Correct: {choice(q,q.correct)}</p>
          <p>{q.marks}/1</p>
        </article>)}
      </> : <p>No submitted snapshot available.</p>}
    </details>
  </section>
}
