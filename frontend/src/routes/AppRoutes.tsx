import { Route, Routes } from 'react-router-dom'
import { AppShell } from '../layouts/AppShell'
import { HomePage } from '../pages/HomePage'
import { SystemStatusPage } from '../pages/SystemStatusPage'

export function AppRoutes() {
  return (
    <AppShell>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/system-status" element={<SystemStatusPage />} />
      </Routes>
    </AppShell>
  )
}
