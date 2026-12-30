export function ResumeArt() {
  return <svg className="art" aria-hidden="true" viewBox="0 0 500 400" fill="none">
    <defs>
      <pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse">
        <circle cx="4" cy="4" r="1.3" fill="#a5efce" opacity=".38"/>
      </pattern>
    </defs>
    <circle cx="246" cy="200" r="168" fill="#ffffff" opacity=".045"/>
    <circle cx="246" cy="200" r="190" stroke="#fff" strokeOpacity=".16" strokeDasharray="5 9"/>
    <path fill="url(#dots)" d="M34 122h125v136H34zm309 81h122v140H343z"/>
    <g transform="rotate(-12 240 204)">
      <rect x="120" y="64" width="222" height="282" rx="18" fill="#58bd9f"/>
    </g>
    <g transform="rotate(7 245 200)">
      <rect x="142" y="47" width="220" height="290" rx="17" fill="#fffdf4"/>
      <circle cx="196" cy="102" r="31" fill="#cce9df"/>
      <circle cx="196" cy="93" r="10" fill="#217767"/>
      <path d="M177 121a19 17 0 0 1 38 0q-19 17-38 0" fill="#217767"/>
      <g strokeLinecap="round" strokeWidth="8">
        <path d="M248 94h76M171 164h64m-64 76h64" stroke="#154d47"/>
        <path d="M248 113h52M171 185h153m-153 16h118m-118 60h153m-153 16h90" stroke="#bbd7ce"/>
      </g>
    </g>
    <g transform="translate(70 227) rotate(-6)">
      <rect width="100" height="76" rx="18" fill="#ffd397"/>
      <path d="m32 26-13 12 13 12m36-24 13 12-13 12M56 18 44 58" stroke="#144740" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>
    </g>
    <circle cx="349" cy="251" r="55" fill="#154d47" stroke="#a5efce" strokeWidth="10"/>
    <path d="m390 292 42 42" stroke="#a5efce" strokeWidth="18" strokeLinecap="round"/>
    <path d="m325 252 16 16 32-34" stroke="#fffdf4" strokeWidth="9" strokeLinecap="round" strokeLinejoin="round"/>
    <path d="M398 52q3 32 32 34-29 3-32 34-4-31-33-34 29-2 33-34M86 76q2 20 20 22-18 2-20 22-2-20-20-22 18-2 20-22" fill="#ffd397"/>
  </svg>
}
