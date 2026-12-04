import { Outlet } from 'react-router-dom'
import AuroraBackground from './AuroraBackground'
import Sidebar from './Sidebar'

/** Dashboard/Profile layout: aurora behind everything, sidebar | main content grid. */
export default function AppShell() {
  return (
    <div className="app-shell">
      <AuroraBackground />
      <Sidebar />
      <main className="main">
        <Outlet />
      </main>
    </div>
  )
}
