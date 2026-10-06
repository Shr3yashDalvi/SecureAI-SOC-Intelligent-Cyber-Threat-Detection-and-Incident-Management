import { useEffect, useState } from 'react'
import { Alert, Card, CardContent, Grid, Typography } from '@mui/material'
import { DashboardOverview, fetchDashboardOverview } from '../../api/dashboard'
import { fetchMlStatus, MlStatus } from '../../api/ml'
import { LoadingState } from '../../components/common/LoadingState'
import { PageHeader } from '../../components/common/PageHeader'
import { ModelStatusCards } from '../../components/ml/ModelStatusCards'

function Metric({ label, value }: { label: string; value: number | string }) {
  return (
    <Card>
      <CardContent>
        <Typography variant="overline" color="text.secondary">
          {label}
        </Typography>
        <Typography variant="h4">{value}</Typography>
      </CardContent>
    </Card>
  )
}

export function AdminDashboardPage() {
  const [overview, setOverview] = useState<DashboardOverview | null>(null)
  const [models, setModels] = useState<MlStatus | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    Promise.all([fetchDashboardOverview(), fetchMlStatus()])
      .then(([dash, status]) => {
        setOverview(dash)
        setModels(status)
      })
      .catch(() => setError('Unable to load admin control center.'))
  }, [])

  if (error) {
    return <Alert severity="error">{error}</Alert>
  }
  if (!overview || !models) {
    return <LoadingState label="Loading admin dashboard" />
  }

  return (
    <>
      <PageHeader
        kicker="Admin"
        title="Control Center"
        subtitle="System health, identity, and model status. Investigation work stays on the SOC overview."
      />
      <Grid container spacing={2} sx={{ mb: 2 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Metric label="Users" value={overview.summary.total_users} />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Metric label="Locked accounts" value={overview.summary.locked_accounts} />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Metric label="Active alerts" value={overview.summary.active_alerts} />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Metric label="Open incidents" value={overview.summary.open_incidents} />
        </Grid>
      </Grid>
      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Typography variant="h6" sx={{ mb: 1 }}>
            Role distribution
          </Typography>
          {overview.role_distribution.map((row) => (
            <Typography key={row.name}>
              {row.name}: {row.count}
            </Typography>
          ))}
        </CardContent>
      </Card>
      <ModelStatusCards status={models} />
    </>
  )
}
