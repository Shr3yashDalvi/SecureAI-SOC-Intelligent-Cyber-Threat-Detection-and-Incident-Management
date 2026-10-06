import { describe, expect, it } from 'vitest'
import { landingPathForRole } from './landing'

describe('landingPathForRole', () => {
  it('sends each role to the correct workspace', () => {
    expect(landingPathForRole('EMPLOYEE')).toBe('/employee')
    expect(landingPathForRole('SECURITY_ANALYST')).toBe('/soc')
    expect(landingPathForRole('ADMIN')).toBe('/admin')
    expect(landingPathForRole('AUDITOR')).toBe('/auditor')
  })
})
