/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { Page, Response } from "@playwright/test"
import { test, expect, uniqueName, newSignedInPage } from "./helpers/fixtures.js"
import { gotoWithRetry, clickAndWaitForApi } from "./helpers/api.js"
import { deleteTableRows, expectTableRows, openTablePage, searchTable, sortTable } from "./helpers/tables.js"

/** Game of the servers created here, the same one as in the `server` fixture. Its title is not translated. */
const TEST_GAME_TITLE = "RimWorld"

/**
 * Creates a server through the server-create popup.
 *
 * @param page - Playwright page instance.
 * @param name - Name of the server to create.
 * @param gameTitle - Title of the game option to select, or null to skip selection.
 * @param selectLoader - Whether to select a loader option.
 * @param selectVersion - Whether to select a version option.
 * @returns the API response for the create request,
 *   or undefined when the flow stops early due to missing selections.
 */
async function createServer(
  page: Page,
  name: string,
  gameTitle: string | null = TEST_GAME_TITLE,
  selectLoader: boolean = true,
  selectVersion: boolean = true,
): Promise<Response | undefined> {
  const createPopupButton = page.locator('button[name="server-create-popup"]')
  await createPopupButton.waitFor({ state: "visible" })
  await expect(createPopupButton).toBeEnabled()
  await createPopupButton.click()

  const nextStepButton = page.locator('button[name="server-next-step"]')

  if (gameTitle == null) {
    await nextStepButton.waitFor({ state: "visible" })
    await expect(nextStepButton).toBeEnabled()
    await nextStepButton.click()
    return
  }

  const gameOption = page.locator(`div[aria-label="server-game"][data-label="${gameTitle}"]`)
  await gameOption.waitFor({ state: "visible" })
  await gameOption.click()

  await nextStepButton.waitFor({ state: "visible" })
  await expect(nextStepButton).toBeEnabled()
  await nextStepButton.click()

  const createButton = page.locator('button[name="server-create"]')

  if (!name) {
    await createButton.waitFor({ state: "visible" })
    await expect(createButton).toBeEnabled()
    await createButton.click()
    return
  }

  const nameInput = page.locator('input[name="server-name"]')
  await nameInput.waitFor({ state: "visible" })
  await nameInput.fill(name)

  if (!selectLoader) {
    await createButton.waitFor({ state: "visible" })
    await expect(createButton).toBeEnabled()
    await createButton.click()
    return
  }

  const loaderField = page.locator('div[aria-label="server-loader"]')
  await loaderField.waitFor({ state: "visible" })
  await loaderField.click()

  const loaderDropdown = page.locator(".select-dropdown")
  await loaderDropdown.waitFor({ state: "visible" })
  await loaderDropdown.locator(".option").first().click()
  await loaderDropdown.waitFor({ state: "hidden" })

  if (!selectVersion) {
    await createButton.waitFor({ state: "visible" })
    await expect(createButton).toBeEnabled()
    await createButton.click()
    return
  }

  const versionField = page.locator('div[aria-label="server-version"]')
  await versionField.waitFor({ state: "visible" })
  await versionField.click()

  const versionDropdown = page.locator(".select-dropdown")
  await versionDropdown.waitFor({ state: "visible" })
  await versionDropdown.locator(".option").first().click()
  await versionDropdown.waitFor({ state: "hidden" })

  return clickAndWaitForApi(
    page,
    'button[name="server-create"]',
    /servers/,
    "POST",
  )
}

/**
 * Searches for a server by name.
 *
 * @param page - Playwright page instance.
 * @param name - Server name to search for.
 * @returns the API response for the search request.
 */
async function searchServer(page: Page, name: string): Promise<Response> {
  const searchInput = page.locator('input[name="search-input"]')
  await searchInput.waitFor({ state: "visible" })
  await searchInput.fill(name)

  return clickAndWaitForApi(
    page,
    'button[name="search-submit"]',
    /servers/,
    "GET",
  )
}

/**
 * Opens a server row action after narrowing the table down by search,
 * so the row is found regardless of pagination.
 *
 * @param page - Playwright page instance.
 * @param name - Server name.
 * @param action - Row action button name (e.g. "server-edit-popup").
 */
async function openServerAction(page: Page, name: string, action: string): Promise<void> {
  await searchServer(page, name)

  const row = page.locator("tr").filter({
    has: page.locator("td", { hasText: name }),
  })
  const button = row.locator(`[name="${action}"]`)
  await button.waitFor({ state: "visible" })
  await expect(button).toBeEnabled()
  await button.click()
}

/**
 * Changes the name in the opened server-edit popup and submits it.
 *
 * @param page - Playwright page instance.
 * @param name - New server name.
 * @returns the API response for the update request.
 */
async function updateServerName(page: Page, name: string): Promise<Response> {
  const nameInput = page.locator('.edit-server-popup input[name="server-name"]')
  await nameInput.waitFor({ state: "visible" })
  await nameInput.fill(name)

  return clickAndWaitForApi(
    page,
    'button[name="server-update"]',
    /servers/,
    "PATCH",
  )
}

test.describe("Servers page", () => {
  test.beforeEach(async ({ page }) => {
    await gotoWithRetry(page, "/servers")
  })

  test("Should close only the dropdown on Escape and reset the loader on game change", async ({ page }) => {
    await page.locator('button[name="server-create-popup"]').click()

    const gameOptions = page.locator('div[aria-label="server-game"]')
    const loaderField = page.locator('div[aria-label="server-loader"]')
    const dropdown = page.locator(".select-dropdown")
    const nextStepButton = page.locator('button[name="server-next-step"]')

    await gameOptions.nth(0).click()
    await nextStepButton.click()

    await loaderField.click()
    await expect(dropdown).toBeVisible()
    await page.keyboard.press("Escape")
    await expect(dropdown).not.toBeVisible()
    await expect(loaderField).toBeVisible()

    await loaderField.click()
    await dropdown.locator(".option").first().click()
    await expect(loaderField.locator(".placeholder")).not.toBeVisible()

    await page.locator(".create-server-popup .right button").first().click()
    await gameOptions.nth(1).click()
    await nextStepButton.click()

    await expect(loaderField.locator(".placeholder")).toBeVisible()
    await page.locator('input[name="server-name"]').fill(uniqueName("server"))
    await page.locator('button[name="server-create"]').click()
    await expect(page.locator(".vue-notification.warn")).toBeVisible()
  })

  test("Should show validation warning on server create with unselected game", async ({ page }) => {
    await createServer(page, uniqueName("server"), null)
    await expect(page.locator(".vue-notification.warn")).toBeVisible()
  })

  test("Should show validation warning on server create with empty name", async ({ page }) => {
    await createServer(page, "")
    await expect(page.locator(".vue-notification.warn")).toBeVisible()
  })

  test("Should show validation warning on server create with unselected loader", async ({ page }) => {
    await createServer(page, uniqueName("server"), TEST_GAME_TITLE, false)
    await expect(page.locator(".vue-notification.warn")).toBeVisible()
  })

  test("Should show validation warning on server create with unselected version", async ({ page }) => {
    await createServer(page, uniqueName("server"), TEST_GAME_TITLE, true, false)
    await expect(page.locator(".vue-notification.warn")).toBeVisible()
  })

  test("Should show server settings button on server create", async ({ api, browser }) => {
    test.setTimeout(100_000)

    const role = await api.createRole(undefined, ["servers_view", "servers_create", "server_view", "games_view"])
    const user = await api.createUser(undefined, role.id)

    const page = await newSignedInPage(browser, user.login, user.password)
    await gotoWithRetry(page, "/servers")

    const name = uniqueName("server")
    api.track("servers", name)

    const response = await createServer(page, name)
    expect(response!.status()).toBe(200)

    const row = page.locator("tr").filter({
      has: page.locator("td", { hasText: name }),
    })

    await expect(
      row.locator('a[aria-label="server-settings"], .status-icon .icon.red')
    ).toBeVisible({ timeout: 90_000 })

    await expect(row.locator(".status-icon .icon.red")).not.toBeVisible()
    await expect(row.locator('a[aria-label="server-settings"]')).toBeVisible()
    await page.context().close()
  })

  test("Should return 409 on server create with existing name", async ({ page, server }) => {
    const response = await createServer(page, server.name)
    expect(response!.status()).toBe(409)
  })

  test("Should return 200 on server search", async ({ page, server }) => {
    const response = await searchServer(page, server.name)
    expect(response.status()).toBe(200)
  })

  test("Should return 404 on server search with fictional name", async ({ page }) => {
    const response = await searchServer(page, "fictional_server")
    expect(response.status()).toBe(404)
  })

  test("Should return 200 on server search reset", async ({ page, server }) => {
    await searchServer(page, server.name)

    const response = await clickAndWaitForApi(
      page,
      'button[name="search-reset"]',
      /servers/,
      "GET",
    )
    expect(response.status()).toBe(200)
  })

  test("Should return 200 on server update", async ({ page, api }) => {
    const server = await api.createServer()
    await openServerAction(page, server.name, "server-edit-popup")

    const response = await updateServerName(page, `${server.name}_updated`)
    expect(response.status()).toBe(200)
  })

  test("Should return 409 on server update with existing name", async ({ page, api, server }) => {
    const own = await api.createServer()
    await openServerAction(page, own.name, "server-edit-popup")

    const response = await updateServerName(page, server.name)
    expect(response.status()).toBe(409)
  })

  test("Should return 204 on server delete", async ({ page, api }) => {
    const server = await api.createServer()
    await openServerAction(page, server.name, "server-delete-popup")

    const response = await clickAndWaitForApi(
      page,
      'button[name="confirm"]',
      /\/servers\/\d+(\?|$)/,
      "DELETE",
    )
    expect(response.status()).toBe(204)
  })
})

test.describe("Servers table", () => {
  test("Should sort, page through and delete several servers", async ({ page, api }) => {
    // One test, because the installation of the servers takes most of the time.
    const prefix = uniqueName("t")
    const first = await api.createServer(`${prefix}_b`)
    const second = await api.createServer(`${prefix}_a`)
    await gotoWithRetry(page, "/servers")

    await test.step("Sort by every column", async () => {
      await searchTable(page, "servers", prefix)

      await sortTable(page, "servers", "name", "desc")
      await expectTableRows(page, [first.id, second.id])
      await sortTable(page, "servers", "name", "asc")
      await expectTableRows(page, [second.id, first.id])

      // Both servers have the same game, loader and version, so only the request is checked.
      for (const column of ["game", "loader", "version"]) {
        await sortTable(page, "servers", column, "desc")
        await sortTable(page, "servers", column, "asc")
      }

      await sortTable(page, "servers", "created_at", "desc")
      await expectTableRows(page, [second.id, first.id])
      await sortTable(page, "servers", "created_at", "asc")
      await expectTableRows(page, [first.id, second.id])
    })

    await test.step("Page through", async () => {
      // One server per page, a full page of them would take too long to install.
      const pattern = /\/api\/v1\/servers\/\?/
      await page.route(pattern, (route) => {
        const url = new URL(route.request().url())
        url.searchParams.set("limit", "1")
        return route.continue({ url: url.href })
      })

      await searchTable(page, "servers", prefix)
      await expectTableRows(page, [first.id])
      await openTablePage(page, "servers", "page-next", 2)
      await expectTableRows(page, [second.id])
      await openTablePage(page, "servers", "page-prev", 1)
      await expectTableRows(page, [first.id])
      await page.unroute(pattern)
    })

    await test.step("Delete the selected servers", async () => {
      await searchTable(page, "servers", prefix)
      await expectTableRows(page, [first.id, second.id])

      const response = await deleteTableRows(page, "servers", [first.id, second.id])
      expect(response.status()).toBe(204)
      await expect(page.locator(".table tbody tr")).toHaveCount(0)
    })
  })
})
