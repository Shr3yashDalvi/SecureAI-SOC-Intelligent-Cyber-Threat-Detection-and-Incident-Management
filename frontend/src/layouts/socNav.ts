export type SocNavItem = {
  label: string
  to: string
  roles?: string[]
  section: string
}

export const socNavItems: SocNavItem[] = [
  { label: 'SOC Overview', to: '/soc', section: 'Overview' },
  { label: 'Security Alerts', to: '/soc/alerts', section: 'Monitor' },
  { label: 'Incidents', to: '/soc/incidents', section: 'Monitor' },
  { label: 'ML Models', to: '/soc/models', section: 'Intelligence' },
  { label: 'Admin Control', to: '/admin', roles: ['ADMIN'], section: 'System' },
  { label: 'Users', to: '/admin/users', roles: ['ADMIN'], section: 'System' },
  { label: 'Auditor Console', to: '/auditor', roles: ['AUDITOR'], section: 'Forensics' },
  { label: 'Audit Logs', to: '/audit', roles: ['ADMIN', 'AUDITOR'], section: 'Forensics' },
]

export function navItemsForRole(role?: string | null): SocNavItem[] {
  return socNavItems.filter((item) => !item.roles || (role ? item.roles.includes(role) : false))
}
