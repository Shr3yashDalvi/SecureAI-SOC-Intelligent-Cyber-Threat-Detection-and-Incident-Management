import { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material'
import axios from 'axios'
import { Link as RouterLink } from 'react-router-dom'
import { CompanyFileItem, downloadFile, listFiles, viewFile } from '../api/files'

function sensitivityColor(value: string): 'default' | 'success' | 'warning' | 'error' | 'info' {
  switch (value) {
    case 'PUBLIC':
      return 'success'
    case 'INTERNAL':
      return 'info'
    case 'CONFIDENTIAL':
      return 'warning'
    case 'RESTRICTED':
      return 'error'
    default:
      return 'default'
  }
}

export function EmployeeFilesPage() {
  const [files, setFiles] = useState<CompanyFileItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [message, setMessage] = useState<string | null>(null)

  useEffect(() => {
    listFiles()
      .then(setFiles)
      .catch(() => setError('Unable to load files.'))
      .finally(() => setLoading(false))
  }, [])

  async function handleView(file: CompanyFileItem) {
    setMessage(null)
    setError(null)
    try {
      await viewFile(file.id)
      setMessage(`Viewed ${file.name}.`)
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 403) {
        setError(err.response.data?.error?.message ?? 'Access Denied')
      } else {
        setError('Unable to view file.')
      }
    }
  }

  async function handleDownload(file: CompanyFileItem) {
    setMessage(null)
    setError(null)
    try {
      await downloadFile(file.id, file.name)
      setMessage(`Downloaded ${file.name}.`)
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 403) {
        setError(err.response.data?.error?.message ?? 'Access Denied')
      } else {
        setError('Unable to download file.')
      }
    }
  }

  return (
    <Box>
      <Stack direction="row" justifyContent="space-between" sx={{ mb: 2 }}>
        <Typography variant="h4" component="h1">
          Company Files
        </Typography>
        <Button component={RouterLink} to="/employee">
          Back
        </Button>
      </Stack>

      {loading ? <CircularProgress aria-label="Loading files" /> : null}
      {!loading && files.length === 0 && !error ? (
        <Alert severity="info">No company files are available.</Alert>
      ) : null}
      {error ? <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert> : null}
      {message ? <Alert severity="success" sx={{ mb: 2 }}>{message}</Alert> : null}

      {files.length > 0 ? (
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>File Name</TableCell>
              <TableCell>Description</TableCell>
              <TableCell>Sensitivity</TableCell>
              <TableCell>Access</TableCell>
              <TableCell align="right">Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {files.map((file) => (
              <TableRow key={file.id}>
                <TableCell>{file.name}</TableCell>
                <TableCell>{file.description ?? '—'}</TableCell>
                <TableCell>
                  <Chip size="small" label={file.sensitivity} color={sensitivityColor(file.sensitivity)} />
                </TableCell>
                <TableCell>{file.can_view ? 'Allowed' : 'Restricted'}</TableCell>
                <TableCell align="right">
                  <Stack direction="row" spacing={1} justifyContent="flex-end">
                    <Button size="small" variant="outlined" onClick={() => void handleView(file)}>
                      View
                    </Button>
                    <Button size="small" variant="contained" onClick={() => void handleDownload(file)}>
                      Download
                    </Button>
                  </Stack>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      ) : null}
    </Box>
  )
}
