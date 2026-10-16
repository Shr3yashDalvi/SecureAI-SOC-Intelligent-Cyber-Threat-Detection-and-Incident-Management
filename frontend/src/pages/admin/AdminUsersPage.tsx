import { useEffect, useState } from 'react'
import {
  Alert,
  Button,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
} from '@mui/material'
import { listUsers, lockUser, unlockUser, UserRecord } from '../../api/users'
import { ConfirmDialog } from '../../components/common/ConfirmDialog'
import { LoadingState } from '../../components/common/LoadingState'
import { PageHeader } from '../../components/common/PageHeader'

export function AdminUsersPage() {
  const [users, setUsers] = useState<UserRecord[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [target, setTarget] = useState<UserRecord | null>(null)

  useEffect(() => {
    listUsers()
      .then(setUsers)
      .catch(() => setError('Unable to load users.'))
  }, [])

  if (error) {
    return <Alert severity="error">{error}</Alert>
  }
  if (users === null) {
    return <LoadingState label="Loading users" />
  }

  return (
    <>
      <PageHeader kicker="Identity" title="Users" subtitle="Lock and unlock use existing Admin APIs only." />
      <Table size="small">
        <TableHead>
          <TableRow>
            <TableCell>Name</TableCell>
            <TableCell>Employee ID</TableCell>
            <TableCell>Role</TableCell>
            <TableCell>Status</TableCell>
            <TableCell>Lock</TableCell>
            <TableCell align="right">Action</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {users.map((user) => (
            <TableRow key={user.id}>
              <TableCell>{user.name}</TableCell>
              <TableCell>{user.employee_code}</TableCell>
              <TableCell>{user.role}</TableCell>
              <TableCell>
                <Chip size="small" label={user.is_active ? 'Active' : 'Inactive'} />
              </TableCell>
              <TableCell>
                {user.is_locked ? (
                  <Chip label="LOCKED" color="error" size="small" sx={{ fontWeight: 700 }} />
                ) : (
                  <Chip label="Unlocked" color="success" variant="outlined" size="small" />
                )}
              </TableCell>
              <TableCell align="right">
                {user.is_locked ? (
                  <Button
                    variant="contained"
                    color="success"
                    size="small"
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
      <ConfirmDialog
        open={Boolean(target)}
        title={target?.is_locked ? 'Unlock account' : 'Lock account'}
        body={`Apply the existing Admin ${target?.is_locked ? 'unlock' : 'lock'} action to ${target?.employee_code}?`}
        confirmLabel="Confirm"
        onClose={() => setTarget(null)}
        onConfirm={() => {
          if (!target) {
            return
          }
          const request = target.is_locked ? unlockUser(target.id) : lockUser(target.id)
          void request.then((updated) => {
            setUsers(users.map((user) => (user.id === updated.id ? updated : user)))
            setTarget(null)
          })
        }}
      />
    </>
  )
}
