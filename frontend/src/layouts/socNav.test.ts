import { describe, expect, it } from 'vitest'
import { navItemsForRole } from './socNav'

describe('SOC navigation RBAC', () => {
  it('hides admin links from analysts', () => {
    const labels = navItemsForRole('SECURITY_ANALYST').map((item) => item.label)
    expect(labels).toContain('SOC Overview')
    expect(labels).toContain('ML Models')
    expect(labels).not.toContain('Users')
    expect(labels).not.toContain('Admin Control')
  })

  it('shows admin links to admins', () => {
    const labels = navItemsForRole('ADMIN').map((item) => item.label)
    expect(labels).toContain('Admin Control')
    expect(labels).toContain('Users')
    expect(labels).toContain('Audit Logs')
  })

  it('keeps auditor console read-only scoped', () => {
    const labels = navItemsForRole('AUDITOR').map((item) => item.label)
    expect(labels).toContain('Auditor Console')
    expect(labels).toContain('Audit Logs')
    expect(labels).not.toContain('Users')
    expect(labels).not.toContain('Admin Control')
  })
})
