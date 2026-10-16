import { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Grid,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import LockOpenOutlinedIcon from '@mui/icons-material/LockOpenOutlined'
import LockOutlinedIcon from '@mui/icons-material/LockOutlined'
import ManageAccountsOutlinedIcon from '@mui/icons-material/ManageAccountsOutlined'
import { DashboardOverview, fetchDashboardOverview } from '../../api/dashboard'
import { fetchMlStatus, MlStatus } from '../../api/ml'
import { listUsers, lockUser, unlockUser, UserRecord } from '../../api/users'
import { ConfirmDialog } from '../../components/common/ConfirmDialog'
import { LoadingState } from '../../components/common/LoadingState'
import { PageHeader } from '../../components/common/PageHeader'
import { ModelStatusCards } from '../../components/ml/ModelStatusCards'

function Metric({
  label,
  value,
  highlight = false,
}: {
  label: string
  value: number | string
  highlight?: boolean
}) {
  return (
    <Card sx={highlight ? { border: '1px solid #f44336', bgcolor: 'rgba(244, 67, 54, 0.05)' } : undefined}>
      <CardContent>
        <Typography variant="overline" color={highlight ? 'error.main' : 'text.secondary'} fontWeight={highlight ? 700 : 500}>
          {label}
        </Typography>
        <Typography variant="h4" color={highlight ? 'error.main' : 'text.primary'}>
          {value}
        </Typography>
      </CardContent>
    </Card>
  )
}

export function AdminDashboardPage() {
  const [overview, setOverview] = useState<DashboardOverview | null>(null)
  const [models, setModels] = useState<MlStatus | null>(null)
  const [users, setUsers] = useState<UserRecord[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [target, setTarget] = useState<UserRecord | null>(null)

  function loadData() {
    Promise.all([fetchDashboardOverview(), fetchMlStatus(), listUsers()])
      .then(([dash, status, userList]) => {
        setOverview(dash)
        setModels(status)
        setUsers(userList)
      })
      .catch(() => setError('Unable to load admin control center data.'))
  }

  useEffect(() => {
    loadData()
  }, [])

  if (error) {
    return <Alert severity="error">{error}</Alert>
  }
  if (!overview || !models || !users) {
    return <LoadingState label="Loading admin dashboard" />
  }

  const lockedCount = users.filter((u) => u.is_locked).length

  return (
    <>
      <PageHeader
        kicker="Admin"
        title="Control Center"
        subtitle="System health, identity containment, and user account management."
      />
      
      {/* Overview Metric Cards */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Metric label="Total Users" value={overview.summary.total_users} />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Metric
            label="Locked Accounts"
            value={lockedCount}
            highlight={lockedCount > 0}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Metric label="Active Alerts" value={overview.summary.active_alerts} />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Metric label="Open Incidents" value={overview.summary.open_incidents} />
        </Grid>
      </Grid>

      {/* Account Security & Direct Unlock / Lock Management Table */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 2 }}>
            <Box>
              <Typography variant="h6" fontWeight={700}>
                User Account Security & Containment
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Directly unlock or lock employee accounts following SOC containment or suspicious activity.
              </Typography>
            </Box>
            <Button
              component={RouterLink}
              to="/admin/users"
              variant="outlined"
              size="small"
              startIcon={<ManageAccountsOutlinedIcon />}
            >
              Full Users Directory
            </Button>
          </Stack>

          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Employee Name</TableCell>
                <TableCell>Employee ID</TableCell>
                <TableCell>Email</TableCell>
                <TableCell>Role</TableCell>
                <TableCell>Account State</TableCell>
                <TableCell align="right">Security Action</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {users.map((user) => (
                <TableRow key={user.id} sx={user.is_locked ? { bgcolor: 'rgba(244, 67, 54, 0.04)' } : undefined}>
                  <TableCell sx={{ fontWeight: 600 }}>{user.name}</TableCell>
                  <TableCell>
                    <Chip label={user.employee_code} size="small" variant="outlined" />
                  </TableCell>
                  <TableCell>{user.email}</TableCell>
                  <TableCell>
                    <Chip label={user.role ?? 'EMPLOYEE'} size="small" />
                  </TableCell>
                  <TableCell>
                    {user.is_locked ? (
                      <Chip
                        icon={<LockOutlinedIcon />}
                        label="LOCKED"
                        color="error"
                        size="small"
                        sx={{ fontWeight: 700 }}
                      />
                    ) : (
                      <Chip
                        label="Active / Unlocked"
                        color="success"
                        variant="outlined"
                        size="small"
                      />
                    )}
                  </TableCell>
                  <TableCell align="right">
                    {user.is_locked ? (
                      <Button
                        variant="contained"
                        color="success"
                        size="small"
                        startIcon={<LockOpenOutlinedIcon />}
                        onClick={() => setTarget(user)}
                        sx={{ fontWeight: 600 }}
                      >
                        Unlock Account
                      </Button>
                    ) : (
                      <Button
                        variant="outlined"
                        color="error"
                        size="small"
                        startIcon={<LockOutlinedIcon />}
                        onClick={() => setTarget(user)}
                      >
                        Lock Account
                      </Button>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Role Distribution Card */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" sx={{ mb: 1.5 }} fontWeight={700}>
            Role Distribution
          </Typography>
          <Grid container spacing={2}>
            {overview.role_distribution.map((row) => (
              <Grid item xs={6} sm={4} md={2.4} key={row.name}>
                <Box sx={{ p: 1.5, border: '1px solid rgba(255,255,255,0.08)', borderRadius: 1.5 }}>
                  <Typography variant="caption" color="text.secondary" display="block">
                    {row.name}
                  </Typography>
                  <Typography variant="h6" fontWeight={700}>
                    {row.count}
                  </Typography>
                </Box>
              </Grid>
            ))}
          </Grid>
        </CardContent>
      </Card>

      {/* ML Model Intelligence Status */}
      <ModelStatusCards status={models} />

      {/* Lock / Unlock Confirmation Dialog */}
      <ConfirmDialog
        open={Boolean(target)}
        title={target?.is_locked ? 'Unlock Employee Account' : 'Lock Employee Account'}
        body={
          target?.is_locked
            ? `Are you sure you want to unlock ${target?.name} (${target?.employee_code})? The employee will be able to log in and access system resources again.`
            : `Are you sure you want to lock ${target?.name} (${target?.employee_code})? This will immediately prevent any further authentication or access.`
        }
        confirmLabel={target?.is_locked ? 'Unlock Account' : 'Lock Account'}
        onClose={() => setTarget(null)}
        onConfirm={() => {
          if (!target) {
            return
          }
          const request = target.is_locked ? unlockUser(target.id) : lockUser(target.id)
          void request.then((updated) => {
            setUsers(users.map((u) => (u.id === updated.id ? updated : u)))
            setTarget(null)
            loadData() // Refresh metrics
          })
        }}
      />
    </>
  )
}
