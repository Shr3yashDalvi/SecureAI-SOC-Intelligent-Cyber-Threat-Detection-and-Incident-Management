import { alpha, createTheme } from '@mui/material/styles'
import { brand, employeeColors } from './tokens'

export const employeeTheme = createTheme({
  palette: {
    mode: 'light',
    primary: { main: brand.indigo },
    secondary: { main: '#087F8C' },
    background: {
      default: employeeColors.background,
      paper: employeeColors.paper,
    },
    text: {
      primary: employeeColors.text,
      secondary: employeeColors.muted,
    },
    divider: employeeColors.border,
  },
  shape: { borderRadius: 12 },
  typography: {
    fontFamily: '"Inter", "Segoe UI", sans-serif',
    h1: { fontWeight: 750, letterSpacing: '-0.035em' },
    h2: { fontWeight: 730, letterSpacing: '-0.025em' },
    h3: { fontWeight: 720, letterSpacing: '-0.02em' },
    h4: { fontWeight: 700, letterSpacing: '-0.015em' },
    h5: { fontWeight: 680 },
    h6: { fontWeight: 650 },
    button: { fontWeight: 650, textTransform: 'none' },
  },
  components: {
    MuiCard: {
      styleOverrides: {
        root: {
          border: `1px solid ${employeeColors.border}`,
          boxShadow: '0 10px 30px rgba(30, 51, 84, 0.06)',
        },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: { borderRadius: 9 },
        contained: { boxShadow: `0 8px 20px ${alpha(brand.indigo, 0.2)}` },
      },
    },
    MuiTableCell: {
      styleOverrides: {
        head: {
          color: employeeColors.muted,
          fontSize: 12,
          fontWeight: 700,
          letterSpacing: '0.04em',
          textTransform: 'uppercase',
        },
      },
    },
  },
})
