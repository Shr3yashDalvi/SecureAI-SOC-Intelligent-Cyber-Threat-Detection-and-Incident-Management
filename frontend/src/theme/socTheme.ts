import { alpha, createTheme } from '@mui/material/styles'
import { brand, socColors } from './tokens'

export const socTheme = createTheme({
  palette: {
    mode: 'dark',
    primary: { main: brand.blue },
    secondary: { main: brand.cyan },
    background: {
      default: socColors.background,
      paper: socColors.panel,
    },
    text: {
      primary: socColors.text,
      secondary: socColors.muted,
    },
    divider: socColors.border,
    success: { main: '#2DD4A8' },
    warning: { main: '#F2C94C' },
    error: { main: '#FF5D6C' },
  },
  shape: { borderRadius: 10 },
  typography: {
    fontFamily: '"Inter", "Segoe UI", sans-serif',
    h1: { fontWeight: 760, letterSpacing: '-0.035em' },
    h2: { fontWeight: 740, letterSpacing: '-0.03em' },
    h3: { fontWeight: 730, letterSpacing: '-0.025em' },
    h4: { fontWeight: 710, letterSpacing: '-0.02em' },
    h5: { fontWeight: 680 },
    h6: { fontWeight: 650 },
    button: { fontWeight: 650, textTransform: 'none' },
    overline: { fontWeight: 750, letterSpacing: '0.12em' },
  },
  components: {
    MuiCard: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
          border: `1px solid ${socColors.border}`,
          boxShadow: '0 16px 40px rgba(0, 0, 0, 0.18)',
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: { backgroundImage: 'none' },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: { borderRadius: 8 },
        contained: { boxShadow: `0 8px 22px ${alpha(brand.blue, 0.2)}` },
      },
    },
    MuiTableCell: {
      styleOverrides: {
        root: { borderColor: socColors.border },
        head: {
          color: socColors.muted,
          fontSize: 11,
          fontWeight: 750,
          letterSpacing: '0.07em',
          textTransform: 'uppercase',
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: { fontWeight: 700, letterSpacing: '0.025em' },
      },
    },
  },
})
