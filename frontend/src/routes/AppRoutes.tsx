import { Route, Routes } from 'react-router-dom'
import { EmployeeLayout } from '../layouts/EmployeeLayout'
import { PublicLayout } from '../layouts/PublicLayout'
import { SocLayout } from '../layouts/SocLayout'
import { AdminDashboardPage } from '../pages/admin/AdminDashboardPage'
import { AdminUsersPage } from '../pages/admin/AdminUsersPage'
import { AuditorConsolePage } from '../pages/auditor/AuditorConsolePage'
import { EmployeeAccountPage } from '../pages/employee/EmployeeAccountPage'
import { EmployeeActivityPage } from '../pages/EmployeeActivityPage'
import { EmployeeFilesPage } from '../pages/EmployeeFilesPage'
import { EmployeeHomePage } from '../pages/EmployeeHomePage'
import { HomePage } from '../pages/HomePage'
import { LoginPage } from '../pages/LoginPage'
import { AlertDetailPage } from '../pages/soc/AlertDetailPage'
import { AlertsPage } from '../pages/soc/AlertsPage'
import { IncidentDetailPage } from '../pages/soc/IncidentDetailPage'
import { IncidentsPage } from '../pages/soc/IncidentsPage'
import { MlModelsPage } from '../pages/soc/MlModelsPage'
import { SocOverviewPage } from '../pages/soc/SocOverviewPage'
import { SystemStatusPage } from '../pages/SystemStatusPage'
import { RequireAuth } from './RequireAuth'
import { RequireRole } from './RequireRole'

const SOC_ROLES = ['SECURITY_ANALYST', 'ADMIN', 'AUDITOR']

export function AppRoutes() {
  return (
    <Routes>
      <Route
        path="/"
        element={
          <PublicLayout>
            <HomePage />
          </PublicLayout>
        }
      />
      <Route
        path="/login"
        element={
          <PublicLayout>
            <LoginPage />
          </PublicLayout>
        }
      />
      <Route
        path="/system-status"
        element={
          <PublicLayout>
            <SystemStatusPage />
          </PublicLayout>
        }
      />
      <Route
        path="/employee"
        element={
          <RequireAuth>
            <EmployeeLayout>
              <EmployeeHomePage />
            </EmployeeLayout>
          </RequireAuth>
        }
      />
      <Route
        path="/employee/files"
        element={
          <RequireAuth>
            <EmployeeLayout>
              <EmployeeFilesPage />
            </EmployeeLayout>
          </RequireAuth>
        }
      />
      <Route
        path="/employee/activity"
        element={
          <RequireAuth>
            <EmployeeLayout>
              <EmployeeActivityPage />
            </EmployeeLayout>
          </RequireAuth>
        }
      />
      <Route
        path="/employee/account"
        element={
          <RequireAuth>
            <EmployeeLayout>
              <EmployeeAccountPage />
            </EmployeeLayout>
          </RequireAuth>
        }
      />
      <Route
        path="/soc"
        element={
          <RequireRole roles={SOC_ROLES}>
            <SocLayout>
              <SocOverviewPage />
            </SocLayout>
          </RequireRole>
        }
      />
      <Route
        path="/soc/alerts"
        element={
          <RequireRole roles={SOC_ROLES}>
            <SocLayout>
              <AlertsPage />
            </SocLayout>
          </RequireRole>
        }
      />
      <Route
        path="/soc/alerts/:id"
        element={
          <RequireRole roles={SOC_ROLES}>
            <SocLayout>
              <AlertDetailPage />
            </SocLayout>
          </RequireRole>
        }
      />
      <Route
        path="/soc/incidents"
        element={
          <RequireRole roles={SOC_ROLES}>
            <SocLayout>
              <IncidentsPage />
            </SocLayout>
          </RequireRole>
        }
      />
      <Route
        path="/soc/incidents/:id"
        element={
          <RequireRole roles={SOC_ROLES}>
            <SocLayout>
              <IncidentDetailPage />
            </SocLayout>
          </RequireRole>
        }
      />
      <Route
        path="/soc/models"
        element={
          <RequireRole roles={SOC_ROLES}>
            <SocLayout>
              <MlModelsPage />
            </SocLayout>
          </RequireRole>
        }
      />
      <Route
        path="/admin"
        element={
          <RequireRole roles={['ADMIN']}>
            <SocLayout>
              <AdminDashboardPage />
            </SocLayout>
          </RequireRole>
        }
      />
      <Route
        path="/admin/users"
        element={
          <RequireRole roles={['ADMIN']}>
            <SocLayout>
              <AdminUsersPage />
            </SocLayout>
          </RequireRole>
        }
      />
      <Route
        path="/auditor"
        element={
          <RequireRole roles={['AUDITOR']}>
            <SocLayout>
              <AuditorConsolePage />
            </SocLayout>
          </RequireRole>
        }
      />
      <Route
        path="/audit"
        element={
          <RequireRole roles={['ADMIN', 'AUDITOR']}>
            <SocLayout>
              <AuditorConsolePage />
            </SocLayout>
          </RequireRole>
        }
      />
    </Routes>
  )
}
