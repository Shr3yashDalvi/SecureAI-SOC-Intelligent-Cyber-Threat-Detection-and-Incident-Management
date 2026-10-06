import { ReactNode } from 'react'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { ThemeProvider, createTheme, CssBaseline } from '@mui/material'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { AlertsPage } from './AlertsPage'
import { AlertDetailPage } from './AlertDetailPage'
import { IncidentsPage } from './IncidentsPage'
import { IncidentDetailPage } from './IncidentDetailPage'
import { RequireRole } from '../../routes/RequireRole'
import * as socApi from '../../api/soc'

vi.mock('../../api/soc', async () => {
  const actual = await vi.importActual<typeof import('../../api/soc')>('../../api/soc')
  return {
    ...actual,
    listAlerts: vi.fn(),
    getAlert: vi.fn(),
    acknowledgeAlert: vi.fn(),
    listIncidents: vi.fn(),
    getIncident: vi.fn(),
    assignIncident: vi.fn(),
    addIncidentNote: vi.fn(),
    addIncidentAction: vi.fn(),
    updateIncidentStatus: vi.fn(),
  }
})

const analystAuth = {
  user: {
    id: 9,
    employee_code: 'SOC-001',
    name: 'Analyst One',
    email: 'analyst@demo.local',
    role: 'SECURITY_ANALYST',
    is_active: true,
    is_locked: false,
  },
  loading: false,
  isAuthenticated: true,
  login: vi.fn(),
  logout: vi.fn(),
}

vi.mock('../../auth/AuthContext', () => ({
  useAuth: () => analystAuth,
}))

function renderPage(ui: ReactNode, path = '/') {
  return render(
    <ThemeProvider theme={createTheme()}>
      <CssBaseline />
      <MemoryRouter initialEntries={[path]}>{ui}</MemoryRouter>
    </ThemeProvider>,
  )
}

describe('SOC pages', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    analystAuth.user.role = 'SECURITY_ANALYST'
  })

  it('renders alert list', async () => {
    vi.mocked(socApi.listAlerts).mockResolvedValue([
      {
        id: 1,
        alert_code: 'ALT-0001',
        event_id: 10,
        risk_assessment_id: 3,
        user_id: 4,
        employee_code: 'EMP-104',
        threat_type: 'POSSIBLE_ACCOUNT_TAKEOVER',
        risk_score: 100,
        severity: 'CRITICAL',
        status: 'ESCALATED',
        created_at: new Date().toISOString(),
      },
    ])
    renderPage(<AlertsPage />)
    expect(screen.getByLabelText(/loading alerts/i)).toBeInTheDocument()
    expect(await screen.findByText('ALT-0001')).toBeInTheDocument()
    expect(screen.getByText('EMP-104')).toBeInTheDocument()
    expect(screen.getByText('POSSIBLE_ACCOUNT_TAKEOVER')).toBeInTheDocument()
  })

  it('shows empty alerts state', async () => {
    vi.mocked(socApi.listAlerts).mockResolvedValue([])
    renderPage(<AlertsPage />)
    expect(await screen.findByText(/no active security alerts/i)).toBeInTheDocument()
  })

  it('shows alert load error', async () => {
    vi.mocked(socApi.listAlerts).mockRejectedValue(new Error('fail'))
    renderPage(<AlertsPage />)
    expect(await screen.findByText(/unable to load alerts/i)).toBeInTheDocument()
  })

  it('renders alert detail with PRE_ML fallback and acknowledge', async () => {
    vi.mocked(socApi.getAlert).mockResolvedValue({
      id: 1,
      alert_code: 'ALT-0001',
      event_id: 10,
      risk_assessment_id: 3,
      user_id: 4,
      employee_code: 'EMP-104',
      threat_type: 'POSSIBLE_ACCOUNT_TAKEOVER',
      risk_score: 100,
      severity: 'CRITICAL',
      status: 'ESCALATED',
      created_at: new Date().toISOString(),
      calculation_mode: 'PRE_ML',
      rule_score: 100,
      behaviour_score: 100,
      ml_score: null,
      anomaly_score: null,
      rf_prediction: null,
      rf_status: 'ML_MODEL_UNAVAILABLE',
      rf_model_version: null,
      if_status: 'ML_MODEL_UNAVAILABLE',
      if_model_version: null,
      raw_anomaly_score: null,
      shap_top_factors: [],
      base_risk: 100,
      final_risk: 100,
      risk_level: 'CRITICAL',
      supporting_threats: ['BRUTE_FORCE', 'MASS_DOWNLOAD'],
      features: { failed_logins_5_min: 18 },
      incident_id: 7,
      incident_code: 'INC-0007',
    })
    vi.mocked(socApi.acknowledgeAlert).mockResolvedValue({
      id: 1,
      alert_code: 'ALT-0001',
      event_id: 10,
      risk_assessment_id: 3,
      user_id: 4,
      employee_code: 'EMP-104',
      threat_type: 'POSSIBLE_ACCOUNT_TAKEOVER',
      risk_score: 100,
      severity: 'CRITICAL',
      status: 'ESCALATED',
      created_at: new Date().toISOString(),
      calculation_mode: 'PRE_ML',
      rule_score: 100,
      behaviour_score: 100,
      ml_score: null,
      anomaly_score: null,
      rf_prediction: null,
      rf_status: 'ML_MODEL_UNAVAILABLE',
      rf_model_version: null,
      if_status: 'ML_MODEL_UNAVAILABLE',
      if_model_version: null,
      raw_anomaly_score: null,
      shap_top_factors: [],
      base_risk: 100,
      final_risk: 100,
      risk_level: 'CRITICAL',
      supporting_threats: ['BRUTE_FORCE'],
      features: {},
      incident_id: 7,
      incident_code: 'INC-0007',
    })

    renderPage(
      <Routes>
        <Route path="/soc/alerts/:id" element={<AlertDetailPage />} />
      </Routes>,
      '/soc/alerts/1',
    )

    expect(await screen.findByText('ALT-0001')).toBeInTheDocument()
    expect(screen.getAllByText(/model unavailable/i).length).toBeGreaterThanOrEqual(2)
    expect(screen.getByText(/calculation mode: pre_ml/i)).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: /acknowledge alert/i }))
    await waitFor(() => expect(socApi.acknowledgeAlert).toHaveBeenCalledWith(1))
  })

  it('renders incident list and detail', async () => {
    vi.mocked(socApi.listIncidents).mockResolvedValue([
      {
        id: 7,
        incident_code: 'INC-0007',
        alert_id: 1,
        title: 'Possible Account Takeover — EMP-104',
        threat_type: 'POSSIBLE_ACCOUNT_TAKEOVER',
        severity: 'CRITICAL',
        risk_score: 100,
        assigned_to: null,
        assigned_employee_code: null,
        status: 'NEW',
        created_at: new Date().toISOString(),
        employee_code: 'EMP-104',
      },
    ])
    renderPage(<IncidentsPage />)
    expect(screen.getByLabelText(/loading incidents/i)).toBeInTheDocument()
    expect(await screen.findByText('INC-0007')).toBeInTheDocument()

    vi.mocked(socApi.getIncident).mockResolvedValue({
      id: 7,
      incident_code: 'INC-0007',
      alert_id: 1,
      title: 'Possible Account Takeover — EMP-104',
      threat_type: 'POSSIBLE_ACCOUNT_TAKEOVER',
      severity: 'CRITICAL',
      risk_score: 100,
      assigned_to: null,
      assigned_employee_code: null,
      status: 'NEW',
      created_at: new Date().toISOString(),
      employee_code: 'EMP-104',
      description: 'System generated',
      calculation_mode: 'FULL',
      rule_score: 100,
      behaviour_score: 100,
      ml_score: 98.5,
      anomaly_score: 92.25,
      rf_prediction: 'ATTACK',
      rf_status: 'OK',
      rf_model_version: 'secureai-rf-v1',
      if_status: 'OK',
      if_model_version: 'secureai-if-v1',
      raw_anomaly_score: -0.2,
      shap_top_factors: [
        {
          feature: 'failed_logins_5_min',
          value: 18,
          contribution: 0.31,
          direction: 'increases_attack_prediction',
        },
      ],
      base_risk: 98.1,
      final_risk: 100,
      risk_level: 'CRITICAL',
      supporting_threats: ['BRUTE_FORCE'],
      features: {},
      timeline: [{ kind: 'event', occurred_at: null, label: 'LOGIN_FAILED', event_type: 'LOGIN_FAILED', count: 18, details: {} }],
      notes: [],
      actions: [],
      alert_code: 'ALT-0001',
      alert_status: 'ESCALATED',
    })
    vi.mocked(socApi.addIncidentNote).mockResolvedValue({
      id: 1,
      incident_id: 7,
      author_id: 9,
      body: 'Investigating EMP-104 takeover sequence.',
      created_at: new Date().toISOString(),
    })

    renderPage(
      <Routes>
        <Route path="/soc/incidents/:id" element={<IncidentDetailPage />} />
      </Routes>,
      '/soc/incidents/7',
    )
    expect(await screen.findByText('Possible Account Takeover — EMP-104')).toBeInTheDocument()
    expect(screen.getByText(/LOGIN_FAILED \(18\)/)).toBeInTheDocument()
    expect(screen.getByText('ML Attack Score')).toBeInTheDocument()
    expect(screen.getByText('98.50')).toBeInTheDocument()
    expect(screen.getByText('Anomaly Risk')).toBeInTheDocument()
    expect(screen.getByText('92.25')).toBeInTheDocument()
    expect(screen.getByText(/failed_logins_5_min/i)).toBeInTheDocument()
    await userEvent.type(screen.getByLabelText(/investigation note/i), 'Investigating EMP-104 takeover sequence.')
    await userEvent.click(screen.getByRole('button', { name: /add note/i }))
    await waitFor(() => expect(socApi.addIncidentNote).toHaveBeenCalled())
  })

  it('blocks employee SOC routes', () => {
    analystAuth.user.role = 'EMPLOYEE'
    renderPage(
      <RequireRole roles={['SECURITY_ANALYST', 'ADMIN', 'AUDITOR']}>
        <AlertsPage />
      </RequireRole>,
    )
    expect(screen.getByRole('alert')).toHaveTextContent(/access denied/i)
  })
})
