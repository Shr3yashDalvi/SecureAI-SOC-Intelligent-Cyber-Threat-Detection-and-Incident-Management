import { Stack, Typography } from '@mui/material'
import { Link as RouterLink } from 'react-router-dom'
import { HighRiskUser } from '../../api/dashboard'
import { StatusBadge } from '../common/StatusBadge'
import { EmptyState } from '../common/EmptyState'

export function HighRiskUsers({ users }: { users: HighRiskUser[] }) {
  if (users.length === 0) {
    return <EmptyState>No high-risk users are currently flagged.</EmptyState>
  }
  return (
    <Stack spacing={1.5}>
      {users.map((user) => (
        <Stack
          key={user.user_id}
          component={RouterLink}
          to="/soc/alerts"
          direction={{ xs: 'column', sm: 'row' }}
          justifyContent="space-between"
          sx={{ color: 'inherit', borderBottom: 1, borderColor: 'divider', pb: 1 }}
        >
          <Typography fontWeight={700}>{user.employee_code}</Typography>
          <StatusBadge label={user.risk_level} tone="risk" />
          <Typography>{user.risk_score}</Typography>
          <Typography color="text.secondary">{user.primary_threat}</Typography>
          <Typography variant="caption" color="text.secondary">
            {user.active_alerts} alerts · {user.open_incidents} incidents
          </Typography>
        </Stack>
      ))}
    </Stack>
  )
}
