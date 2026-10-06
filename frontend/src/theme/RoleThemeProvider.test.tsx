import { describe, expect, it } from 'vitest'
import { themeModeForRole } from './RoleThemeProvider'

describe('role theme selection', () => {
  it('maps employee to light and SOC roles to dark', () => {
    expect(themeModeForRole('EMPLOYEE')).toBe('light')
    expect(themeModeForRole(undefined)).toBe('light')
    expect(themeModeForRole('SECURITY_ANALYST')).toBe('dark')
    expect(themeModeForRole('ADMIN')).toBe('dark')
    expect(themeModeForRole('AUDITOR')).toBe('dark')
  })
})
