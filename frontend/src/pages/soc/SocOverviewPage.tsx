import { useEffect, useState } from 'react'
import { Alert, Button, Card, CardContent, Grid, Typography } from '@mui/material'
import { DashboardOverview, fetchDashboardOverview } from '../../api/dashboard'
import { DistributionChart, riskDistributionColor } from '../../components/charts/DistributionChart'
import { TrendChart } from '../../components/charts/TrendChart'
import { LoadingState } from '../../components/common/LoadingState'
import { PageHeader } from '../../components/common/PageHeader'
import { SecuritySignalMonitor } from '../../components/ml/SignalMonitor'
import { HighRiskUsers } from '../../components/soc/HighRiskUsers'
import { LiveSecurityFeed } from '../../components/soc/LiveSecurityFeed'

function SummaryCard({ label, value }: { label: string; value: number }) {
  return (
    <Card>
      <CardContent>
        <Typography variant="overline" color="text.secondary">
          {label}
        </Typography>
        <Typography variant="h4" fontWeight={800}>
          {value}
        </Typography>
      </CardContent>
    </Card>
  )
}

export function SocOverviewPage() {
  const [data, setData] = useState<DashboardOverview | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchDashboardOverview()
      .then(setData)
      .catch(() => setError('Unable to load SOC overview.'))
  }, [])

  if (error) {
    return <Alert severity="error">{error}</Alert>
  }
  if (data === null) {
    return <LoadingState label="Loading SOC overview" />
  }

  return (
    <>
      <PageHeader
        kicker="Command center"
        title="SOC Overview"
        subtitle="Live-looking snapshot from FastAPI aggregations. Refresh reloads the current API state."
        action={
          <Button variant="outlined" onClick={() => fetchDashboardOverview().then(setData)}>
            Refresh snapshot
          </Button>
        }
      />
      <Grid container spacing={2} sx={{ mb: 2 }}>
        <Grid item xs={12} sm={6} md={4}>
          <SummaryCard label="Critical Risks" value={data.summary.critical_risks} />
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <SummaryCard label="Active Alerts" value={data.summary.active_alerts} />
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <SummaryCard label="Open Incidents" value={data.summary.open_incidents} />
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <SummaryCard label="High-Risk Users" value={data.summary.high_risk_users} />
        </Grid>
        <Grid item xs={12} sm={6} md={4}>
          <SummaryCard label="Events Today" value={data.summary.security_events_today} />
        </Grid>
      </Grid>
      <Grid container spacing={2}>
        <Grid item xs={12} md={6} xl={4}>
          <Card>
            <CardContent>
              <DistributionChart
                title="Risk distribution"
                data={data.risk_distribution}
                colorFor={riskDistributionColor}
              />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6} xl={4}>
          <Card>
            <CardContent>
              <DistributionChart title="Threat distribution" data={data.threat_distribution} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} xl={4}>
          <Card>
            <CardContent>
              <TrendChart data={data.activity_trend} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <SecuritySignalMonitor signal={data.signal_monitor} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="subtitle1" fontWeight={700} sx={{ mb: 1.5 }}>
                High-risk users
              </Typography>
              <HighRiskUsers users={data.high_risk_users} />
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="subtitle1" fontWeight={700} sx={{ mb: 1.5 }}>
                Security feed
              </Typography>
              <LiveSecurityFeed events={data.recent_events} />
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </>
  )
}
