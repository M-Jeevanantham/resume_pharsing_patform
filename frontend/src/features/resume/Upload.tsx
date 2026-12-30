import { Button } from '../../components/ui/button'
import { Input } from '../../components/ui/input'
import { useEffect, useRef, useState } from 'react'

export function Upload({ csrf, onComplete }: { csrf: string; onComplete?: (status?: string, message?: string) => void | Promise<void> }) {
  const [file, setFile] = useState<File>()
  const [progress, setProgress] = useState<number>()
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [canValidate, setCanValidate] = useState(false)
  const [validating, setValidating] = useState(false)
  const operation = useRef('')
  const request = useRef<XMLHttpRequest | null>(null)
  const touched = useRef(false)
  useEffect(() => {
    const controller = new AbortController()
    fetch('/api/v1/resumes/processing-status', {signal: controller.signal})
      .then(r => r.json()).then(data => {
        if (!touched.current && data.status === 'received') {
          setCanValidate(true)
          setMessage('Your resume has been received. Continue checking it.')
        }
        if (!touched.current && data.status === 'validated') {
          setCanValidate(true)
          setMessage('Your resume passed document validation. Continue to extraction.')
        }
      }).catch(() => {})
    return () => { controller.abort(); request.current?.abort() }
  }, [])
  function select(next?: File) {
    if (!next || request.current || validating) return
    touched.current = true
    setCanValidate(false)
    setError('')
    if (!/\.pdf$/i.test(next.name) || !next.size || next.size > 5_000_000) {
      setFile(undefined)
      setError('Choose a PDF up to 5 MB.')
      setMessage('')
      return
    }
    operation.current = crypto.randomUUID()
    setFile(next)
    setMessage('')
  }
  async function validateResume() {
    setValidating(true)
    setError('')
    setMessage('Checking your resume…')
    try {
      const response = await fetch('/api/v1/resumes/validate', {
        method: 'POST',
        headers: {'X-CSRF-Token': csrf},
      })
      const data = await response.json()
      if (!response.ok) {
        setCanValidate(![401, 409, 422].includes(response.status))
        setError(response.status === 401 ? 'Your session expired. Sign in again.' :
          data.detail || 'Validation failed. Please retry.')
        setMessage('')
      } else if (data.status === 'resume') {
        setCanValidate(false)
        setMessage('Resume validated. Extracting your information and calculating role matches…')
        const extracted = await fetch('/api/v1/resumes/extract', {
          method: 'POST', headers: {'X-CSRF-Token': csrf},
        })
        const result = await extracted.json()
        if (!extracted.ok && [401,409,422].includes(extracted.status)) {
          setError(result.detail || 'Please select a new PDF and retry.')
          setMessage('')
          return
        }
        if (!extracted.ok) throw new Error(result.detail || 'Resume extraction failed.')
        if (result.status === 'eligible') {
          setMessage(`Eligible for ${result.roles.join(' and ')}. You can proceed to the technical assessment.`)
        } else if (result.status === 'not_eligible') {
          setMessage(result.message || 'Your application did not meet the current role matching threshold.')
        } else {
          throw new Error('Application status unavailable. Please retry.')
        }
        await onComplete?.(result.status, result.message)
      } else {
        setCanValidate(false)
        setMessage('Please upload a resume.')
      }
    } catch (error) {
      setCanValidate(true)
      setError(error instanceof Error ? error.message : 'Connection interrupted. Retry validation.')
      setMessage('')
    } finally {
      setValidating(false)
    }
  }
  function upload() {
    if (!file || request.current) return
    const xhr = new XMLHttpRequest()
    request.current = xhr
    setProgress(0)
    setError('')
    setMessage('')
    xhr.open('POST', '/api/v1/resumes/upload')
    xhr.setRequestHeader('Content-Type', 'application/pdf')
    xhr.setRequestHeader('Idempotency-Key', operation.current)
    xhr.setRequestHeader('X-CSRF-Token', csrf)
    xhr.timeout = 90000
    xhr.responseType = 'json'
    xhr.upload.onprogress = e => { if (e.lengthComputable) setProgress(Math.round(e.loaded * 100 / e.total)) }
    xhr.onload = () => {
      if (xhr.status === 200) {
        setFile(undefined)
        setCanValidate(true)
        setMessage('Your resume has been received.')
        void validateResume()
      }
      else setError(xhr.status === 401 ? 'Your session expired. Sign in again.' :
        xhr.response?.detail || 'Upload failed. Please retry.')
    }
    xhr.ontimeout = xhr.onerror = () => setError('Connection interrupted. Retry this upload.')
    xhr.onloadend = () => { request.current = null; setProgress(undefined) }
    xhr.send(file)
  }
  return <section className="upload-box" onDragOver={e => e.preventDefault()}
    onDrop={e => { e.preventDefault(); select(e.dataTransfer.files[0]) }}>
    <label>Choose a PDF or drop it here
      <Input type="file" accept=".pdf,application/pdf" disabled={progress !== undefined || validating}
        onChange={e => { select(e.target.files?.[0]); e.target.value = '' }} />
    </label>
    <small>Up to 5 MB and 10 pages</small>
    {file && <><p>{file.name} · {Math.ceil(file.size / 1000)} KB</p>
      <Button disabled={progress !== undefined || validating} onClick={upload}>Upload resume</Button></>}
    {canValidate && <Button disabled={validating || progress !== undefined} onClick={() => void validateResume()}>
      {validating ? 'Checking resume…' : 'Retry validation'}
    </Button>}
    {progress !== undefined && <p role="status">{progress < 100 ? 'Uploading ' + progress + '%' : 'Receiving PDF…'}</p>}
    {error&&<p className="upload-error" role="alert">{error}</p>}
    <p role="status">{message}</p>
  </section>
}
