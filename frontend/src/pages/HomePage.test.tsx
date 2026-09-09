import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { ThemeProvider, createTheme, CssBaseline } from '@mui/material'
import { describe, expect, it } from 'vitest'
import { HomePage } from '../pages/HomePage'

describe('HomePage', () => {
  it('renders the product name and status link', () => {
    render(
      <ThemeProvider theme={createTheme()}>
        <CssBaseline />
        <MemoryRouter>
          <HomePage />
        </MemoryRouter>
      </ThemeProvider>,
    )

    expect(screen.getByRole('heading', { name: 'SecureAI SOC' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /employee portal login/i })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /open system status/i })).toBeInTheDocument()
  })
})
