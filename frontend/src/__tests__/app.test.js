import { describe, it, expect } from 'vitest'

describe('app bootstrap', () => {
  it('should have valid menu config', async () => {
    const { sidebarSections } = await import('@/config/menu')
    expect(Array.isArray(sidebarSections)).toBe(true)
    expect(sidebarSections.length).toBeGreaterThan(0)
  })

  it('should export filterMenuByRole', async () => {
    const { filterMenuByRole } = await import('@/config/menu')
    expect(typeof filterMenuByRole).toBe('function')
  })

  it('should export pageToPath and pathToPage', async () => {
    const { pageToPath, pathToPage } = await import('@/config/menu')
    expect(typeof pageToPath).toBe('object')
    expect(typeof pathToPage).toBe('object')
  })
})
