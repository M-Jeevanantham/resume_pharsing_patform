import { createRoot } from 'react-dom/client'
import { Login } from './features/auth/Login'
import './styles.css'

document.title = import.meta.env.VITE_APP_TITLE?.trim() || document.title
const root = document.getElementById('root')
if (!root) throw new Error('Missing application root')
createRoot(root).render(<Login />)
