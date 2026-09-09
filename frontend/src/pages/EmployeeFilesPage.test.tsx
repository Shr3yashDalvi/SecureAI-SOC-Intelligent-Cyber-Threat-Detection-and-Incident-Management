import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { ThemeProvider, createTheme, CssBaseline } from '@mui/material'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { EmployeeFilesPage } from '../pages/EmployeeFilesPage'
import * as filesApi from '../api/files'

vi.mock('../api/files', async () => {
  const actual = await vi.importActual<typeof import('../api/files')>('../api/files')
  return {
    ...actual,
    listFiles: vi.fn(),
    viewFile: vi.fn(),
    downloadFile: vi.fn(),
  }
})

describe('EmployeeFilesPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders loading then file list', async () => {
    vi.mocked(filesApi.listFiles).mockResolvedValue([
      {
        id: 1,
        name: 'employee-policy.pdf',
        description: 'Policy',
        sensitivity: 'INTERNAL',
        can_view: true,
        can_download: true,
        created_at: new Date().toISOString(),
      },
    ])

    render(
      <ThemeProvider theme={createTheme()}>
        <CssBaseline />
        <MemoryRouter>
          <EmployeeFilesPage />
        </MemoryRouter>
      </ThemeProvider>,
    )

    expect(screen.getByLabelText(/loading files/i)).toBeInTheDocument()
    expect(await screen.findByText('employee-policy.pdf')).toBeInTheDocument()
    expect(screen.getByText('INTERNAL')).toBeInTheDocument()
  })

  it('shows empty state', async () => {
    vi.mocked(filesApi.listFiles).mockResolvedValue([])
    render(
      <ThemeProvider theme={createTheme()}>
        <CssBaseline />
        <MemoryRouter>
          <EmployeeFilesPage />
        </MemoryRouter>
      </ThemeProvider>,
    )
    expect(await screen.findByText(/no company files are available/i)).toBeInTheDocument()
  })

  it('shows access denied on restricted view', async () => {
    vi.mocked(filesApi.listFiles).mockResolvedValue([
      {
        id: 2,
        name: 'admin-user-export.csv',
        description: 'Restricted',
        sensitivity: 'RESTRICTED',
        can_view: false,
        can_download: false,
        created_at: new Date().toISOString(),
      },
    ])
    vi.mocked(filesApi.viewFile).mockRejectedValue({
      isAxiosError: true,
      response: {
        status: 403,
        data: { error: { message: 'You do not have permission to access this file.' } },
      },
    })

    // Make axios.isAxiosError return true for our fake error
    const axios = await import('axios')
    vi.spyOn(axios.default, 'isAxiosError').mockReturnValue(true)

    render(
      <ThemeProvider theme={createTheme()}>
        <CssBaseline />
        <MemoryRouter>
          <EmployeeFilesPage />
        </MemoryRouter>
      </ThemeProvider>,
    )

    await screen.findByText('admin-user-export.csv')
    await userEvent.click(screen.getAllByRole('button', { name: /view/i })[0])
    await waitFor(() => {
      expect(screen.getByText(/you do not have permission/i)).toBeInTheDocument()
    })
  })
})
