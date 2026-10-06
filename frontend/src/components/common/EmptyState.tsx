import { Alert } from '@mui/material'

export function EmptyState({ children }: { children: string }) {
  return (
    <Alert severity="info" role="status">
      {children}
    </Alert>
  )
}
