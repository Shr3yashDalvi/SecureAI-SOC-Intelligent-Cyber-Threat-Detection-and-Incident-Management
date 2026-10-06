import { render, screen } from '@testing-library/react'
import { ThemeProvider, createTheme, CssBaseline } from '@mui/material'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { AuditorConsolePage } from './AuditorConsolePage'
import * as auditApi from '../../api/audit'

vi.mock('../../api/audit', async () => {
  const actual = await vi.importActual<typeof import('../../api/audit')>('../../api/audit')
  return { ...actual, listAuditLogs: vi.fn() }
})

describe('Auditor console', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders audit records and empty-filter copy', async () => {
    vi.mocked(auditApi.listAuditLogs).mockResolvedValue([])
    render(
      <ThemeProvider theme={createTheme()}>
        <CssBaseline />
        <MemoryRouter>
          <AuditorConsolePage />
        </MemoryRouter>
      </ThemeProvider>,
    )
    expect(await screen.findByText(/no audit records match the selected filters/i)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /lock/i })).not.toBeInTheDocument()
  })
})
