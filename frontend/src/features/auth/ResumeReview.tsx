import { Badge } from '../../components/ui/badge'
import { Card } from '../../components/ui/card'

type Review = {
  name:string|null; email:string|null; phone:string|null; skills:string[]
  experience:string[]; education:string[]; certifications:string[]; achievements:string[]
  links:string[]; matches:Record<string,number>
}

export function ResumeReview({review}:{review:Review}) {
  const sections = ['education','experience','certifications','achievements','links'] as const
  return <section className="review-stack" aria-label="Resume review">
    <Card className="match-card">
      <h2>Your skill matches</h2>
      <p>Based on the skills identified in your resume.</p>
      <div className="match-pair">
        {Object.entries(review.matches).map(([role,value])=>
          <div key={role}><span>{role}</span><strong>{value}%</strong>
            <progress aria-label={role} max={100} value={value}/>
          </div>)}
      </div>
    </Card>
    <Card className="resume-review">
      <h2>Resume details</h2>
      <dl>{(['name','email','phone'] as const).map(key=>
        <div key={key}><dt>{key}</dt><dd>{review[key] || 'Not detected'}</dd></div>)}</dl>
      <h3>Identified skills</h3>
      <div className="flex flex-wrap gap-2">
        {review.skills.length ? review.skills.map(skill=><Badge key={skill}>{skill}</Badge>) : 'No skills detected'}
      </div>
      {sections.map(key=><details key={key} open={key==='education' || key==='experience'}>
        <summary>{key}</summary>
        {review[key].length ? <ul>{review[key].map((value,i)=><li key={i}>{value}</li>)}</ul> : <p>Not detected</p>}
      </details>)}
    </Card>
  </section>
}
