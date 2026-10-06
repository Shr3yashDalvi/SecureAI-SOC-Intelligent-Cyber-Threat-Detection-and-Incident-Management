import { useEffect, useMemo, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Chip,
  MenuItem,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from '@mui/material'
import axios from 'axios'
import { CompanyFileItem, downloadFile, listFiles, viewFile } from '../api/files'
import { EmptyState } from '../components/common/EmptyState'
import { LoadingState } from '../components/common/LoadingState'
import { PageHeader } from '../components/common/PageHeader'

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
  const [query, setQuery] = useState('')
  const [classification, setClassification] = useState('ALL')

  useEffect(() => {
    listFiles()
      .then(setFiles)
      .catch(() => setError('Unable to load files.'))
      .finally(() => setLoading(false))
  }, [])

  const visible = useMemo(
    () =>
      files.filter((file) => {
        const matchesQuery = file.name.toLowerCase().includes(query.toLowerCase())
        const matchesClass = classification === 'ALL' || file.sensitivity === classification
        return matchesQuery && matchesClass
      }),
    [files, query, classification],
  )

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
      <PageHeader
        kicker="Documents"
        title="Company Files"
        subtitle="Search and open documents you are authorized to view."
      />
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1.5} sx={{ mb: 2 }}>
        <TextField
          size="small"
          label="Search files"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
        />
        <TextField
          select
          size="small"
          label="Classification"
          value={classification}
          onChange={(event) => setClassification(event.target.value)}
          sx={{ minWidth: 180 }}
        >
          {['ALL', 'PUBLIC', 'INTERNAL', 'CONFIDENTIAL', 'RESTRICTED'].map((value) => (
            <MenuItem key={value} value={value}>
              {value}
            </MenuItem>
          ))}
        </TextField>
      </Stack>
      {loading ? <LoadingState label="Loading files" /> : null}
      {!loading && files.length === 0 && !error ? (
        <EmptyState>No company files are available.</EmptyState>
      ) : null}
      {error ? (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      ) : null}
      {message ? (
        <Alert severity="success" sx={{ mb: 2 }}>
          {message}
        </Alert>
      ) : null}
      {visible.length > 0 ? (
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>File Name</TableCell>
              <TableCell>Description</TableCell>
              <TableCell>Classification</TableCell>
              <TableCell>Access</TableCell>
              <TableCell align="right">Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {visible.map((file) => (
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
      {!loading && files.length > 0 && visible.length === 0 ? (
        <Typography color="text.secondary">No files match the current filters.</Typography>
      ) : null}
    </Box>
  )
}
