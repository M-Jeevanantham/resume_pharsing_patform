// Run after npm run build. Only the local build and synthetic API fixtures are served.
import { createServer } from 'node:http'
import { readFileSync, existsSync, mkdtempSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { execFile } from 'node:child_process'
import { promisify } from 'node:util'

const browser = process.env.CHROME_PATH || [
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
].find(existsSync)
if (!browser) throw new Error('Set CHROME_PATH to a Chromium browser.')

function fixture() {
  const mode = location.search.slice(1)
  let signedIn = mode !== 'login'
  let warnings = 0
  let owner
  window.fetch = async (url, options={}) => {
    if (url.includes('/assessments/')) {
      const tab = new Headers(options.headers).get('X-Assessment-Tab')
      if (!tab || (owner && tab!==owner)) return Response.json({detail:'Wrong tab'},{status:423})
      owner = tab
    }
    if (url.endsWith('/violations')) return Response.json({violations:++warnings,submitted:warnings===3})
    if (url.includes('/admin/candidates?')) return Response.json({items:[{applicant_id:'one',display_name:'Test User'}]})
    if (url.endsWith('/detail')) return Response.json({display_name:'Test User',extracted_skills:[],incidents:[],review:[]})
    if (url.endsWith('/answers')) return Response.json({saved:true,revision:1})
    if (url.endsWith('/login')) signedIn = true
    const data = url.endsWith('/me')
      ? {name:mode==='legacy'?'Google Candidate':mode==='missing'?'':mode==='completed'?'R.K. Example':'Test User', role:mode==='admin'?'admin':'candidate', csrf:'test'}
      : url.endsWith('/summary')
        ? ['legacy','missing','completed'].includes(mode)?{status:'assessment_completed'}:mode==='ready'?{status:'eligible',roles:['AI Engineering'],review:{
          name:'Fixture User',email:'candidate@example.test',phone:null,education:['Computer Science'],experience:['Engineer'],
          skills:['Python','Kubernetes'],certifications:[],links:[],achievements:[],matches:{'AI Engineering':80,'DevOps Engineering':42.5}
        }}:mode==='resume' ? {status:'eligible',roles:['AI Engineering'],assessment:{status:'in_progress'}} : {status:'no_application'}
        : url.endsWith('/current') || url.endsWith('/start')
          ? {id:'1',questions:[{id:1,question:'Sample question',options:['One','Two']}],answers:{},revision:0,remainingSeconds:900,deadline:Date.now()/1000+900,violations:0}
          : {statistics:{accepted:1,rejected:0,uploads:3,total_candidates:1,completed_assessments:1,pending_assessments:1},
            role_breakdown:{'Both roles':1},recent_activity:[{name:'Fixture User',status:'in_progress'}],skill_distribution:{python:3},items:[]}
    return Response.json(data,{status:signedIn?200:401})
  }
}

async function verify() {
  const sleep = () => new Promise(resolve=>setTimeout(resolve,50))
  for (const width of [375,1280]) {
    for (const mode of ['login','ready','resume','admin','legacy','missing','completed']) {
      const frame = document.createElement('iframe')
      frame.width = width
      frame.height = 800
      frame.src = '/?' + mode
      const loaded = new Promise(resolve=>frame.onload=resolve)
      document.body.append(frame)
      await loaded
      const doc = frame.contentDocument
      const find = async selector => {
        for (let i=0;i<30;i++) {
          const el = doc.querySelector(selector)
          if (el) return el
          await sleep()
        }
        throw new Error(mode+' missing '+selector)
      }
      const layout = () => {
        const main = doc.querySelector('.admin-main') || doc.documentElement
        if (main.scrollWidth > main.clientWidth+1) throw new Error(mode+' overflow '+width)
      }
      if (['legacy','missing','completed'].includes(mode)) {
        await find('.completion-screen')
        const heading=await find('.welcome')
        const expected=mode==='completed'?'Hello, R.K. Example':'Welcome'
        if(heading.textContent!==expected)throw new Error('Incorrect greeting')
        if(doc.querySelector('.resume-review'))throw new Error('Review exposed after assessment')
      } else if (mode==='login') {
        const form = await find('form')
        const email = await find('input[type=email]')
        email.focus()
        if(doc.activeElement!==email)throw new Error('Email focus unavailable')
        layout()
        for (const el of form.elements) {
          if (el.tagName !== 'INPUT') continue
          const setter = Object.getOwnPropertyDescriptor(frame.contentWindow.HTMLInputElement.prototype,'value').set
          setter.call(el,el.type==='email'?'test@example.test':'fixture')
          el.dispatchEvent(new Event('input',{bubbles:true}))
        }
        await sleep()
        form.requestSubmit()
        await find('input[type=file]')
      } else if (mode==='resume'||mode==='ready') {
        await find('[data-slot=card] h3')
        const button = await find('[data-slot=card] button')
        if (doc.querySelectorAll('[data-slot=card] button').length!==1 || doc.querySelector('input[type=file]')) throw new Error('Competing actions')
        if (mode==='ready') {
          const review=await find('.resume-review')
          if(!review.textContent.includes('Fixture User') || !review.textContent.includes('Python') ||
            !doc.body.textContent.includes('80%') || !doc.body.textContent.includes('42.5%'))throw new Error('Missing resume review')
        } else if(doc.querySelector('.resume-review')) throw new Error('Unexpected review after start')
        layout()
        const win=frame.contentWindow
        const send=type=>win.dispatchEvent(new win.Event(type,{cancelable:true}))
        if(!send('copy'))throw new Error('Clipboard blocked before exam')
        button.click()
        const radio = await find('input[type=radio]')
        radio.click()
        await find('input:checked')
        if(doc.querySelector('.resume-review'))throw new Error('Review still visible')
        send('cut')
        doc.dispatchEvent(new win.Event('fullscreenchange'))
        win.dispatchEvent(new win.KeyboardEvent('keydown',{ctrlKey:true,key:'p'}))
        await sleep()
        if(doc.querySelector('.exam-warning'))throw new Error('Unexpected warning')
        for (let i=0;i<3;i++) {
          if(mode==='resume'){
            if(send('contextmenu'))throw new Error('Right-click was not blocked')
          }else if(i===0){
            if(send('paste'))throw new Error('Paste allowed')
          }else if(i===1){
            Object.defineProperty(doc,'hidden',{configurable:true,value:true})
            doc.dispatchEvent(new win.Event('visibilitychange'))
            doc.dispatchEvent(new win.Event('visibilitychange'))
            Object.defineProperty(doc,'hidden',{configurable:true,value:false})
            doc.dispatchEvent(new win.Event('visibilitychange'))
          }else{
            if(win.dispatchEvent(new win.KeyboardEvent('keydown',{key:'c',ctrlKey:true,cancelable:true})))throw new Error('Copy allowed')
          }
          await sleep()
          const warning=await find('.exam-warning')
          if(i<2 && !warning.textContent.includes('Warning '+(i+1)+' of 3'))throw new Error('Wrong warning count')
          layout()
        }
        await find('.completion-screen')
        if (!doc.body.textContent.includes('Final warning')) throw new Error('Missing third warning')
      } else {
        await find('.metric-card')
        if(!(await find('.completion-ring')).textContent.includes('50%'))throw new Error('Missing completion data')
        if (doc.querySelectorAll('.metric-card').length!==4) throw new Error('Expected four metrics')
        layout()
        const nav = await find('nav button:nth-child(2)')
        if (parseFloat(frame.contentWindow.getComputedStyle(nav).fontSize)<12) throw new Error('Hidden navigation')
        nav.click()
        await find('input[aria-label="Search candidates"]')
        const view = await find('.table-action')
        await find('[data-slot=table]')
        view.click()
        const section = await find('dialog[open] .review summary')
        section.focus()
        if(doc.activeElement!==section)throw new Error('Detail focus unavailable')
        section.click()
        await find('dialog details[open]')
        const close = await find('.detail-close')
        close.click()
        await sleep()
      }
      layout()
      frame.remove()
    }
  }
  document.body.textContent='CHECK_PASSED'
}

const server = createServer((req,res)=>{
  if (req.url==='/check') {
    res.setHeader('Content-Type','text/html')
    return res.end('<body><script>('+verify+')().catch(e=>document.body.textContent="ERROR "+e.message)</script>')
  }
  if (/^\/assets\/[\w.-]+\.(js|css)$/.test(req.url)) {
    res.setHeader('Content-Type',req.url.endsWith('js')?'application/javascript':'text/css')
    return res.end(readFileSync('dist'+req.url))
  }
  if (!req.url.startsWith('/?')) return res.writeHead(404).end()
  res.setHeader('Content-Type','text/html')
  res.end(readFileSync('dist/index.html','utf8').replace('<head>','<head><script>('+fixture+')()</script>'))
})
server.listen(0,'127.0.0.1',async ()=>{
  try {
    const {stdout} = await promisify(execFile)(browser,[
      '--headless','--disable-background-networking','--no-first-run','--no-default-browser-check',
      '--user-data-dir='+mkdtempSync(join(tmpdir(),'ri-ui-')),
      '--virtual-time-budget=20000','--dump-dom','http://127.0.0.1:'+server.address().port+'/check',
    ],{windowsHide:true,timeout:45000})
    if (!stdout.includes('<body>CHECK_PASSED')) throw new Error(stdout.slice(0,200))
    console.log('PASS: synthetic login, upload control, resume review, warning sequence, submission, completed-account greetings and administrator navigation at 375 and 1280 px')
  } finally {
    server.close()
  }
})
