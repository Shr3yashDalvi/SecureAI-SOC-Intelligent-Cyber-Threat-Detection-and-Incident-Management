import { Box, CircularProgress, Skeleton, Stack } from '@mui/material'

export function LoadingState({ label }: { label: string }) {
  return (
    <Stack spacing={2}>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
        <CircularProgress size={22} aria-label={label} />
      </Box>
      <Skeleton variant="rounded" height={88} />
      <Skeleton variant="rounded" height={220} />
    </Stack>
  )
}
