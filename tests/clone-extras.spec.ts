import { test, expect } from '@playwright/test'

// What the WordPress server used to do and the copy now does by itself.

test('search lists matching pages', async ({ page }) => {
  await page.goto('/search/?s=housing')
  await expect(page.locator('#ffc-results article').first()).toBeVisible()
  await expect(page.locator('#ffc-results article a').first()).toHaveAttribute('href', /^\.\.\//)
})

test('search says so when nothing matches', async ({ page }) => {
  await page.goto('/search/?s=zzqqxx')
  await expect(page.locator('#ffc-results')).toContainText('No Results Found')
})

test('an unknown address shows the site menu', async ({ page }) => {
  await page.goto('/404.html')
  await expect(page.locator('header a').first()).toBeVisible()
  await expect(page.locator('#left-area')).toContainText('No Results Found')
  await expect(page.locator('#ffc-standard-footer')).toHaveCount(1)
})
