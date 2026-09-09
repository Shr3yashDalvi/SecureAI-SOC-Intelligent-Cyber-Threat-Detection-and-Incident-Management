import { Route, Routes } from 'react-router-dom'
import { AppShell } from '../layouts/AppShell'
import { EmployeeActivityPage } from '../pages/EmployeeActivityPage'
import { EmployeeFilesPage } from '../pages/EmployeeFilesPage'
import { EmployeeHomePage } from '../pages/EmployeeHomePage'
import { HomePage } from '../pages/HomePage'
import { LoginPage } from '../pages/LoginPage'
import { SystemStatusPage } from '../pages/SystemStatusPage'
import { RequireAuth } from './RequireAuth'

export function AppRoutes() {
  return (
    <AppShell>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/system-status" element={<SystemStatusPage />} />
        <Route
          path="/employee"
          element={
            <RequireAuth>
              <EmployeeHomePage />
            </RequireAuth>
          }
        />
        <Route
          path="/employee/files"
          element={
            <RequireAuth>
              <EmployeeFilesPage />
            </RequireAuth>
          }
        />
        <Route
          path="/employee/activity"
          element={
            <RequireAuth>
              <EmployeeActivityPage />
            </RequireAuth>
          }
        />
      </Routes>
    </AppShell>
  )
}
