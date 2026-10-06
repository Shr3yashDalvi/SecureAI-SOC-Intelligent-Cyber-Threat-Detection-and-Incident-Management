import { render, screen } from '@testing-library/react'
import { ThemeProvider, createTheme, CssBaseline } from '@mui/material'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { MlModelsPage } from './MlModelsPage'
import * as mlApi from '../../api/ml'

vi.mock('../../api/ml', async () => {
  const actual = await vi.importActual<typeof import('../../api/ml')>('../../api/ml')
  return { ...actual, fetchMlStatus: vi.fn() }
})

describe('ML models page', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders Random Forest and Isolation Forest status', async () => {
    vi.mocked(mlApi.fetchMlStatus).mockResolvedValue({
      calculation_mode: 'FULL',
      random_forest: {
        status: 'OK',
        model_version: 'secureai-rf-v1',
        trees: 200,
        feature_count: 12,
      },
      isolation_forest: {
        status: 'OK',
        model_version: 'secureai-if-v1',
        feature_count: 14,
        normalization: 'robust_minmax_inverted_decision_function',
      },
    })
    render(
      <ThemeProvider theme={createTheme()}>
        <CssBaseline />
        <MlModelsPage />
      </ThemeProvider>,
    )
    expect(await screen.findByText('Random Forest')).toBeInTheDocument()
    expect(screen.getByText('Isolation Forest')).toBeInTheDocument()
    expect(screen.getByText(/secureai-rf-v1/)).toBeInTheDocument()
    expect(screen.getByText(/secureai-if-v1/)).toBeInTheDocument()
    expect(screen.getAllByText('LOADED').length).toBeGreaterThanOrEqual(2)
  })
})
