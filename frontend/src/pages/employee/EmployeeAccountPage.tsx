import { Card, CardContent, Stack, Typography } from '@mui/material'
import { useAuth } from '../../auth/AuthContext'
import { PageHeader } from '../../components/common/PageHeader'

export function EmployeeAccountPage() {
  const { user } = useAuth()
  return (
    <>
      <PageHeader kicker="Account" title="Account information" subtitle="Your company identity and portal status." />
      <Card>
        <CardContent>
          <Stack spacing={1}>
            <Typography>Name: {user?.name}</Typography>
            <Typography>Employee ID: {user?.employee_code}</Typography>
            <Typography>Email: {user?.email}</Typography>
            <Typography>Role: {user?.role}</Typography>
            <Typography>Status: {user?.is_locked ? 'Locked' : 'Active'}</Typography>
          </Stack>
        </CardContent>
      </Card>
    </>
  )
}
