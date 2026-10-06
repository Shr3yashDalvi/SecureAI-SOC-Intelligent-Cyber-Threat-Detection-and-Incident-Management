import {
  AdminPanelSettingsOutlined,
  DashboardOutlined,
  FactCheckOutlined,
  GroupsOutlined,
  HubOutlined,
  MenuOpenOutlined,
  NotificationsActiveOutlined,
  PolicyOutlined,
  PsychologyOutlined,
  ReceiptLongOutlined,
} from '@mui/icons-material'
import MenuIcon from '@mui/icons-material/Menu'
import {
  AppBar,
  Avatar,
  Box,
  Chip,
  Divider,
  Drawer,
  IconButton,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Stack,
  Toolbar,
  Tooltip,
  Typography,
} from '@mui/material'
import { ReactNode, useEffect, useMemo, useState } from 'react'
import { Link as RouterLink, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { fetchHealth } from '../api/health'
import { brand, socColors } from '../theme/tokens'
import { navItemsForRole } from './socNav'

const drawerWidth = 252

const icons: Record<string, ReactNode> = {
  '/soc': <DashboardOutlined />,
  '/soc/alerts': <NotificationsActiveOutlined />,
  '/soc/incidents': <PolicyOutlined />,
  '/soc/models': <PsychologyOutlined />,
  '/admin': <AdminPanelSettingsOutlined />,
  '/admin/users': <GroupsOutlined />,
  '/auditor': <FactCheckOutlined />,
  '/audit': <ReceiptLongOutlined />,
}

function roleLabel(role?: string | null) {
  return (role ?? 'SOC').replace(/_/g, ' ')
}

export function SocLayout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const [mobileOpen, setMobileOpen] = useState(false)
  const [healthy, setHealthy] = useState<boolean | null>(null)
  const items = useMemo(() => navItemsForRole(user?.role), [user?.role])

  useEffect(() => {
    fetchHealth()
      .then((result) => setHealthy(result.status === 'ok'))
      .catch(() => setHealthy(false))
  }, [])

  const navigation = (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      <Stack direction="row" alignItems="center" spacing={1.25} sx={{ px: 2.5, py: 2.5 }}>
        <Box
          sx={{
            width: 38,
            height: 38,
            borderRadius: 2,
            display: 'grid',
            placeItems: 'center',
            background: `linear-gradient(135deg, ${brand.blue}, ${brand.cyan})`,
            color: '#071018',
          }}
        >
          <HubOutlined fontSize="small" />
        </Box>
        <Box>
          <Typography fontWeight={800} letterSpacing="0.04em">
            SECUREAI
          </Typography>
          <Typography variant="caption" color="text.secondary" letterSpacing="0.12em">
            SOC COMMAND
          </Typography>
        </Box>
      </Stack>
      <Divider />
      <Box sx={{ px: 1.25, py: 2, overflowY: 'auto' }}>
        {Array.from(new Set(items.map((item) => item.section))).map((section) => (
          <Box key={section} sx={{ mb: 2 }}>
            <Typography variant="overline" color="text.secondary" sx={{ px: 1.5 }}>
              {section}
            </Typography>
            <List disablePadding>
              {items
                .filter((item) => item.section === section)
                .map((item) => {
                  const active =
                    item.to === '/soc'
                      ? location.pathname === '/soc'
                      : location.pathname.startsWith(item.to)
                  return (
                    <ListItemButton
                      key={item.to}
                      component={RouterLink}
                      to={item.to}
                      selected={active}
                      onClick={() => setMobileOpen(false)}
                      sx={{
                        borderRadius: 2,
                        my: 0.35,
                        minHeight: 42,
                        '&.Mui-selected': {
                          bgcolor: 'rgba(79,140,255,.14)',
                          border: '1px solid rgba(79,140,255,.22)',
                        },
                      }}
                    >
                      <ListItemIcon sx={{ minWidth: 38, color: active ? 'primary.main' : 'text.secondary' }}>
                        {icons[item.to]}
                      </ListItemIcon>
                      <ListItemText
                        primary={item.label}
                        primaryTypographyProps={{ fontSize: 13.5, fontWeight: active ? 700 : 550 }}
                      />
                    </ListItemButton>
                  )
                })}
            </List>
          </Box>
        ))}
      </Box>
      <Box sx={{ mt: 'auto', p: 2, borderTop: 1, borderColor: 'divider' }}>
        <Stack direction="row" spacing={1.25} alignItems="center">
          <Avatar sx={{ width: 34, height: 34, bgcolor: 'primary.main', fontSize: 12 }}>
            {user?.name
              .split(' ')
              .map((part) => part[0])
              .join('')
              .slice(0, 2)}
          </Avatar>
          <Box sx={{ minWidth: 0 }}>
            <Typography variant="body2" fontWeight={650} noWrap>
              {user?.name}
            </Typography>
            <Typography variant="caption" color="text.secondary" noWrap>
              {roleLabel(user?.role)}
            </Typography>
          </Box>
        </Stack>
      </Box>
    </Box>
  )

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh', bgcolor: 'background.default' }}>
      <Drawer
        variant="permanent"
        sx={{
          display: { xs: 'none', md: 'block' },
          width: drawerWidth,
          '& .MuiDrawer-paper': {
            width: drawerWidth,
            bgcolor: socColors.panel,
            borderRightColor: socColors.border,
          },
        }}
        open
      >
        {navigation}
      </Drawer>
      <Drawer
        variant="temporary"
        open={mobileOpen}
        onClose={() => setMobileOpen(false)}
        ModalProps={{ keepMounted: true }}
        sx={{
          display: { xs: 'block', md: 'none' },
          '& .MuiDrawer-paper': { width: drawerWidth, bgcolor: socColors.panel },
        }}
      >
        {navigation}
      </Drawer>
      <Box sx={{ flexGrow: 1, minWidth: 0 }}>
        <AppBar
          position="sticky"
          elevation={0}
          sx={{
            bgcolor: 'rgba(8,11,16,.88)',
            backdropFilter: 'blur(16px)',
            borderBottom: 1,
            borderColor: 'divider',
          }}
        >
          <Toolbar sx={{ minHeight: 64, gap: 1.5 }}>
            <Tooltip title="Open navigation">
              <IconButton
                color="inherit"
                onClick={() => setMobileOpen(true)}
                sx={{ display: { md: 'none' } }}
                aria-label="Open navigation"
              >
                <MenuIcon />
              </IconButton>
            </Tooltip>
            <Box sx={{ flexGrow: 1 }}>
              <Typography variant="body2" fontWeight={700}>
                SecureAI Operations
              </Typography>
              <Typography variant="caption" color="text.secondary">
                {roleLabel(user?.role)}
              </Typography>
            </Box>
            <Chip
              size="small"
              variant="outlined"
              color={healthy === true ? 'success' : healthy === false ? 'error' : 'default'}
              label={
                healthy === true
                  ? 'SYSTEM OPERATIONAL'
                  : healthy === false
                    ? 'SYSTEM UNAVAILABLE'
                    : 'CHECKING SYSTEM'
              }
            />
            <Tooltip title="Sign out">
              <IconButton
                color="inherit"
                onClick={() => {
                  void logout().then(() => navigate('/login'))
                }}
                aria-label="Sign out"
              >
                <MenuOpenOutlined />
              </IconButton>
            </Tooltip>
          </Toolbar>
        </AppBar>
        <Box component="main" sx={{ p: { xs: 2, sm: 3, xl: 4 }, maxWidth: 1720, mx: 'auto' }}>
          {children}
        </Box>
      </Box>
    </Box>
  )
}
