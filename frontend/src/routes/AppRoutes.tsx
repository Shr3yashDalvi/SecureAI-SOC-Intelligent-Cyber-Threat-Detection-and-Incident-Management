import { Route, Routes } from 'react-router-dom'
import { AppShell } from '../layouts/AppShell'
import { EmployeeActivityPage } from '../pages/EmployeeActivityPage'
import { EmployeeFilesPage } from '../pages/EmployeeFilesPage'
import { EmployeeHomePage } from '../pages/EmployeeHomePage'
import { HomePage } from '../pages/HomePage'
import { LoginPage } from '../pages/LoginPage'
import { AlertDetailPage } from '../pages/soc/AlertDetailPage'
import { AlertsPage } from '../pages/soc/AlertsPage'
import { IncidentDetailPage } from '../pages/soc/IncidentDetailPage'
import { IncidentsPage } from '../pages/soc/IncidentsPage'
import { SystemStatusPage } from '../pages/SystemStatusPage'
import { RequireAuth } from './RequireAuth'
import { RequireRole } from './RequireRole'

const SOC_ROLES = ['SECURITY_ANALYST', 'ADMIN', 'AUDITOR']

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
        <Route
          path="/soc/alerts"
          element={
            <RequireRole roles={SOC_ROLES}>
              <AlertsPage />
            </RequireRole>
          }
        />
        <Route
          path="/soc/alerts/:id"
          element={
            <RequireRole roles={SOC_ROLES}>
              <AlertDetailPage />
            </RequireRole>
          }
        />
        <Route
          path="/soc/incidents"
          element={
            <RequireRole roles={SOC_ROLES}>
              <IncidentsPage />
            </RequireRole>
          }
        />
        <Route
          path="/soc/incidents/:id"
          element={
            <RequireRole roles={SOC_ROLES}>
              <IncidentDetailPage />
            </RequireRole>
          }
        />
      </Routes>
    </AppShell>
  )
}
