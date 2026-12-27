/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { Browser, Page } from "@playwright/test"
import { test, expect, newSignedInPage, type Api, type RoleData, type UserData } from "./helpers/fixtures.js"
import { gotoWithRetry } from "./helpers/api.js"
import { getTableRow, searchTable } from "./helpers/tables.js"

const API = "/api/v1"

/**
 * Creates a user with the given permissions and signs in.
 *
 * @param browser - Playwright browser instance.
 * @param api - Client that creates the role and the user.
 * @param permissions - Names of the permissions of the role.
 * @returns signed in page with the user and the role; the context of the page is closed by the caller.
 */
async function signInWith(
  browser: Browser,
  api: Api,
  permissions: string[],
): Promise<{ page: Page, user: UserData, role: RoleData }> {
  const role = await api.createRole(undefined, permissions)
  const user = await api.createUser(undefined, role.id)
  const page = await newSignedInPage(browser, user.login, user.password)
  return { page, user, role }
}

test.describe("Permissions", () => {
  test("Should hide the pages and refuse the requests without permissions", async ({ api, browser }) => {
    // Loads several pages one after another.
    test.slow()

    const { page } = await signInWith(browser, api, [])

    for (const path of ["/", "/servers", "/users", "/roles"]) {
      await gotoWithRetry(page, path)
      await expect(page.locator('.menu [name="settings"], .menu [aria-label="settings"]')).toBeVisible()
      await expect(page.locator(".page .block")).toHaveCount(0)
    }

    for (const name of ["dashboard", "servers", "users", "roles"]) {
      await expect(page.locator(`.menu [name="${name}"], .menu [aria-label="${name}"]`)).toHaveCount(0)
    }

    for (const path of ["servers/", "users/", "roles/", "metrics/host/cpu/all", "metrics/host/disk"]) {
      expect((await page.request.get(`${API}/${path}`)).status(), path).toBe(403)
    }
    await page.context().close()
  })

  test("Should only show users and roles with view permissions", async ({ api, browser, user, role }) => {
    const { page } = await signInWith(browser, api, ["users_view", "roles_view"])

    for (const { kind, name, id, entity } of [
      { kind: "users", name: user.login, id: user.id, entity: "user" },
      { kind: "roles", name: role.name, id: role.id, entity: "role" },
    ] as const) {
      await gotoWithRetry(page, `/${kind}`)
      await searchTable(page, kind, name)
      await getTableRow(page, id).locator("input.checkbox").check()

      for (const button of [`${entity}-create-popup`, `${entity}-edit-popup`, `${entity}-delete-popup`, `${kind}-delete-popup`]) {
        await expect(page.locator(`button[name="${button}"]`)).toHaveCount(0)
      }

      expect((await page.request.post(`${API}/${kind}/`, {
        data: kind === "users"
          ? { login: "e2e_test_forbidden", password: "password", role_id: role.id }
          : { name: "e2e_test_forbidden", permissions: [] },
      })).status()).toBe(403)
      expect((await page.request.patch(`${API}/${kind}/${id}`, { data: {} })).status()).toBe(403)
      expect((await page.request.delete(`${API}/${kind}/${id}`)).status()).toBe(403)
      expect((await page.request.delete(`${API}/${kind}/batch`, { data: [id] })).status()).toBe(403)
    }
    await page.context().close()
  })

  test("Should only show the server with view permissions", async ({ api, browser, server }) => {
    const { page } = await signInWith(browser, api, ["servers_view", "server_view", "games_view"])

    await gotoWithRetry(page, "/servers")
    await searchTable(page, "servers", server.name)
    const row = getTableRow(page, server.id)
    await expect(row.locator('[name="server-settings"], [aria-label="server-settings"]')).toBeVisible()
    for (const name of ["server-create-popup", "server-edit-popup", "server-delete-popup"]) {
      await expect(page.locator(`button[name="${name}"]`)).toHaveCount(0)
    }

    await gotoWithRetry(page, `/servers/${server.gameName}/${server.id}`)
    await expect(page.locator(".block.info .fields")).toBeVisible()
    for (const name of ["server-start", "server-stop", "server-restart"]) {
      await expect(page.locator(`button[name="${name}"]`)).toHaveCount(0)
    }
    await expect(page.locator('input[name="server-console"]')).toHaveCount(0)
    await expect(page.locator(".block .chart")).toHaveCount(0)

    const url = `${API}/servers/${server.id}`
    for (const action of ["start", "stop", "restart", "cancel"]) {
      expect((await page.request.post(`${url}/${action}`)).status(), action).toBe(403)
    }
    expect((await page.request.post(`${url}/execute`, { data: { command: "help" } })).status()).toBe(403)
    expect((await page.request.get(`${url}/files/`, { params: { path: "/" } })).status()).toBe(403)
    expect((await page.request.get(`${API}/metrics/servers/${server.id}/cpu/all`)).status()).toBe(403)
    expect((await page.request.delete(url)).status()).toBe(403)
    await page.context().close()
  })

  test("Should follow changed role permissions without a reload", async ({ api, browser }) => {
    const { page, role } = await signInWith(browser, api, ["users_view"])
    const createButton = page.locator('button[name="user-create-popup"]')
    await gotoWithRetry(page, "/users")
    await expect(page.locator(".page .block.users")).toBeVisible()
    await expect(createButton).toHaveCount(0)

    // A reload would lose the mark.
    await page.evaluate(() => document.body.setAttribute("data-e2e", "same-page"))

    await api.updateRolePermissions(role.id, ["users_view", "users_create"])
    await expect(createButton).toBeVisible()

    await api.updateRolePermissions(role.id, ["users_view"])
    await expect(createButton).toHaveCount(0)

    await api.updateRolePermissions(role.id, [])
    await expect(page.locator(".page .block.users")).toHaveCount(0)
    await expect(page.locator('body[data-e2e="same-page"]')).toHaveCount(1)

    expect((await page.request.get(`${API}/users/`)).status()).toBe(403)
    await page.context().close()
  })

  test("Should follow another role of the user without a reload", async ({ api, browser }) => {
    const { page, user } = await signInWith(browser, api, ["roles_view"])
    const createButton = page.locator('button[name="role-create-popup"]')
    await gotoWithRetry(page, "/roles")
    await expect(page.locator(".page .block.roles")).toBeVisible()
    await expect(createButton).toHaveCount(0)
    await page.evaluate(() => document.body.setAttribute("data-e2e", "same-page"))

    const newRole = await api.createRole(undefined, ["roles_view", "roles_create"])
    await api.updateUserRole(user.id, newRole.id)

    await expect(createButton).toBeVisible()
    await expect(page.locator('body[data-e2e="same-page"]')).toHaveCount(1)
    await page.context().close()
  })
})
