/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { Browser, Page } from "@playwright/test"
import { test, expect, newSignedInPage, type Api } from "./helpers/fixtures.js"
import { gotoWithRetry, clickAndWaitForApi, selectOption } from "./helpers/api.js"
import { getTableRow, searchTable } from "./helpers/tables.js"

test.describe("Settings page", () => {
  test.beforeEach(async ({ page }) => {
    await gotoWithRetry(page, "/settings")
  })

  test("Should return 200 on general settings save", async ({ page }) => {
    const response = await clickAndWaitForApi(
      page,
      'button[name="settings-save-general"]',
      /settings/,
      "PATCH",
    )
    expect(response.status()).toBe(200)
  })

  test("Should return 409 on credentials update with invalid old password", async ({ page }) => {
    const securityTab = page.locator('.tabs .nav button[name="security"]')
    await securityTab.waitFor({ state: "visible" })
    await expect(securityTab).toBeEnabled()
    await securityTab.click()

    const oldPasswordInput = page.locator('input[name="old-password"]')
    await oldPasswordInput.waitFor({ state: "visible" })
    await oldPasswordInput.fill("wrong")

    const newPasswordInput = page.locator('input[name="new-password"]')
    await newPasswordInput.waitFor({ state: "visible" })
    await newPasswordInput.fill("wrong")

    const response = await clickAndWaitForApi(
      page,
      'button[name="settings-save-security"]',
      /credentials/,
      "PATCH",
    )
    expect(response.status()).toBe(409)
  })

  test("Should return 400 on credentials update with empty old password", async ({ page }) => {
    const securityTab = page.locator('.tabs .nav button[name="security"]')
    await securityTab.waitFor({ state: "visible" })
    await expect(securityTab).toBeEnabled()
    await securityTab.click()

    const newPasswordInput = page.locator('input[name="new-password"]')
    await newPasswordInput.waitFor({ state: "visible" })
    await newPasswordInput.fill("wrong")

    const response = await clickAndWaitForApi(
      page,
      'button[name="settings-save-security"]',
      /credentials/,
      "PATCH",
    )
    expect(response.status()).toBe(400)
  })

  test("Should return 204 on credentials update", async ({ page }) => {
    const securityTab = page.locator('.tabs .nav button[name="security"]')
    await securityTab.waitFor({ state: "visible" })
    await expect(securityTab).toBeEnabled()
    await securityTab.click()

    const response = await clickAndWaitForApi(
      page,
      'button[name="settings-save-security"]',
      /credentials/,
      "PATCH",
    )
    expect(response.status()).toBe(204)
  })
})

test.describe("Settings page general tab", () => {
  /**
   * Opens the settings as a new user, so the settings of the test account stay as they are.
   *
   * @param browser - Playwright browser instance.
   * @param api - Client that creates the user.
   * @returns signed in page; its context is closed by the caller.
   */
  async function openSettings(browser: Browser, api: Api): Promise<Page> {
    const role = await api.createRole(undefined, ["roles_view"])
    const user = await api.createUser(undefined, role.id)
    const page = await newSignedInPage(browser, user.login, user.password)

    await gotoWithRetry(page, "/settings")
    return page
  }

  /**
   * Chooses an option and saves the general settings.
   *
   * @param page - Playwright page instance.
   * @param name - Setting to change.
   * @param value - New value.
   */
  async function saveSetting(page: Page, name: "theme" | "language" | "timezone", value: string): Promise<void> {
    await selectOption(page, name, value)

    const response = await clickAndWaitForApi(page, 'button[name="settings-save-general"]', /settings/, "PATCH")
    expect(response.status()).toBe(200)
    expect((await response.json())[name]).toBe(value)
  }

  test("Should apply the theme at once and after a reload", async ({ browser, api }) => {
    // Loads several pages one after another.
    test.slow()

    const page = await openSettings(browser, api)

    for (const theme of ["cobalt_light", "cobalt_dark"]) {
      await saveSetting(page, "theme", theme)
      await expect(page.locator("html")).toHaveAttribute("data-theme", theme)

      await page.reload()
      await expect(page.locator("html")).toHaveAttribute("data-theme", theme)
    }
    await page.context().close()
  })

  test("Should apply the language at once and after a reload", async ({ browser, api }) => {
    // Loads several pages one after another.
    test.slow()

    const page = await openSettings(browser, api)
    const menuItem = page.locator('.menu [aria-label="settings"], .menu [name="settings"]')
    const texts = new Set<string>()

    for (const language of ["ru", "uk", "en"]) {
      await saveSetting(page, "language", language)
      await expect(page.locator("html")).toHaveAttribute("lang", language)
      texts.add(await menuItem.innerText())

      await page.reload()
      await expect(page.locator("html")).toHaveAttribute("lang", language)
    }

    // Every language has its own text, whatever it is.
    expect(texts.size).toBe(3)
    await page.context().close()
  })

  test("Should keep the language on Login page after logout", async ({ browser, api }) => {
    const page = await openSettings(browser, api)
    await saveSetting(page, "language", "uk")

    await page.locator('.menu button[name="logout"]').click()
    await expect(page).toHaveURL(/\/login/)
    await page.reload()

    await expect(page.locator('input[name="login"]')).toBeVisible()
    await expect(page.locator("html")).toHaveAttribute("lang", "uk")
    await page.context().close()
  })

  test("Should show the dates in the chosen timezone", async ({ browser, api }) => {
    // Loads several pages one after another.
    test.slow()

    const page = await openSettings(browser, api)
    const role = await api.createRole()
    const date = getTableRow(page, role.id).locator('[data-field="created_at"] .value')
    const dates = new Set<string>()

    // Half a day apart, so the shown time differs whatever the format is.
    for (const timezone of ["UTC", "UTC+12"]) {
      await gotoWithRetry(page, "/settings")
      await saveSetting(page, "timezone", timezone)

      await gotoWithRetry(page, "/roles")
      await searchTable(page, "roles", role.name)
      dates.add(await date.innerText())
    }

    expect(dates.size).toBe(2)
    await page.context().close()
  })
})
