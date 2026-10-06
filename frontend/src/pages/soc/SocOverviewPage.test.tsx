import { render, screen } from '@testing-library/react'
import { ReactNode } from 'react'
import { ThemeProvider, createTheme, CssBaseline } from '@mui/material'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { SocOverviewPage } from './SocOverviewPage'
import * as dashboardApi from '../../api/dashboard'

vi.mock('recharts', async () => {
  const actual = await vi.importActual<typeof import('recharts')>('recharts')
  return {
    ...actual,
    ResponsiveContainer: ({ children }: { children: ReactNode }) => <div>{children}</div>,
  }
})

vi.mock('../../api/dashboard', async () => {
  const actual = await vi.importActual<typeof import('../../api/dashboard')>('../../api/dashboard')
  return { ...actual, fetchDashboardOverview: vi.fn() }
})

const overview = {
  generated_at: new Date().toISOString(),
  summary: {
    critical_risks: 1,
    active_alerts: 1,
    open_incidents: 1,
    high_risk_users: 1,
    security_events_today: 4,
    total_users: 8,
    locked_accounts: 0,
  },
  risk_distribution: [{ name: 'CRITICAL', count: 1 }],
  threat_distribution: [{ name: 'POSSIBLE_ACCOUNT_TAKEOVER', count: 1 }],
  activity_trend: [{ date: '2026-10-06', event_count: 4, high_risk_count: 1 }],
  recent_events: [
    {
      id: 1,
      event_id: 'EVT-1',
      occurred_at: new Date().toISOString(),
      event_type: 'LOGIN_FAILED',
      employee_code: 'EMP-104',
      resource: '/login',
      is_suspicious: true,
    },
  ],
  high_risk_users: [
    {
      user_id: 4,
      employee_code: 'EMP-104',
      risk_score: 100,
      risk_level: 'CRITICAL',
      primary_threat: 'POSSIBLE_ACCOUNT_TAKEOVER',
      active_alerts: 1,
      open_incidents: 1,
    },
  ],
  signal_monitor: {
    ml_score: 100,
    anomaly_score: 100,
    rule_score: 100,
    behaviour_score: 100,
    final_risk: 100,
    calculation_mode: 'FULL',
  },
  role_distribution: [{ name: 'EMPLOYEE', count: 5 }],
}

describe('SOC overview', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders summary cards, feed, and high-risk users', async () => {
    vi.mocked(dashboardApi.fetchDashboardOverview).mockResolvedValue(overview)
    render(
      <ThemeProvider theme={createTheme()}>
        <CssBaseline />
        <MemoryRouter>
          <SocOverviewPage />
        </MemoryRouter>
      </ThemeProvider>,
    )
    expect(screen.getByLabelText(/loading soc overview/i)).toBeInTheDocument()
    expect(await screen.findByText('SOC Overview')).toBeInTheDocument()
    expect(screen.getByText('Critical Risks')).toBeInTheDocument()
    expect(screen.getByText('LOGIN_FAILED')).toBeInTheDocument()
    expect(screen.getAllByText('EMP-104').length).toBeGreaterThan(0)
    expect(screen.getByText(/threat signal monitor/i)).toBeInTheDocument()
  })

  it('shows an error state', async () => {
    vi.mocked(dashboardApi.fetchDashboardOverview).mockRejectedValue(new Error('fail'))
    render(
      <ThemeProvider theme={createTheme()}>
        <CssBaseline />
        <MemoryRouter>
          <SocOverviewPage />
        </MemoryRouter>
      </ThemeProvider>,
    )
    expect(await screen.findByText(/unable to load soc overview/i)).toBeInTheDocument()
  })
})
