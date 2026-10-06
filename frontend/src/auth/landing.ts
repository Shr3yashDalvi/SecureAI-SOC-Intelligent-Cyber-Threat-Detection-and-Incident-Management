export function landingPathForRole(role?: string | null): string {
  switch (role) {
    case 'SECURITY_ANALYST':
      return '/soc'
    case 'ADMIN':
      return '/admin'
    case 'AUDITOR':
      return '/auditor'
    default:
      return '/employee'
  }
}
