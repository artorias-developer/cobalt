/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { test, expect, newSignedInPage, uniqueName } from "./helpers/fixtures.js"
import { gotoWithRetry, clickAndWaitForApi, waitForApi } from "./helpers/api.js"
import { emptyMetricHistory, expectLiveChart, trackMetric } from "./helpers/live.js"

test.describe("Dashboard page", () => {
  test.beforeEach(async ({ page }) => {
    await gotoWithRetry(page, "/")
  })

  for (const block of ["cpu", "ram", "disk", "logs"]) {
    test(`Should show ${block} block on dashboard page open`, async ({ page }) => {
      await expect(page.locator(`.page .block.${block}`)).toBeVisible()
    })
  }

  test("Should return 200 on disk metrics reload", async ({ page }) => {
    const response = await clickAndWaitForApi(
      page,
      '.block.disk button[name="reload"]',
      /disk/,
      "GET",
    )
    expect(response.status()).toBe(200)
  })

  test("Should hide disk metrics reload on dashboard page open with restricted role", async ({ api, browser }) => {
    const role = await api.createRole(undefined, ["dashboard_view"])
    const user = await api.createUser(undefined, role.id)

    const userPage = await newSignedInPage(browser, user.login, user.password)
    await gotoWithRetry(userPage, "/")

    await expect(userPage.locator(".page .block.disk")).toBeVisible()
    await expect(userPage.locator('.block.disk button[name="reload"]')).toHaveCount(0)
    await userPage.context().close()
  })
})

test.describe("Dashboard page live data", () => {
  for (const metric of ["cpu", "ram"] as const) {
    test(`Should show the ${metric} history on dashboard page open`, async ({ page }) => {
      // The page gets no live values, so the chart can only show the end of the history.
      await page.routeWebSocket(/\/api\/v1\/ws/, () => {})

      const responsePromise = waitForApi(page, new RegExp(`/host/${metric}/all`), "GET")
      await gotoWithRetry(page, "/")
      const history = await (await responsePromise).json()

      expect(history.length).toBeGreaterThan(0)
      await expect(page.locator(`.block.${metric} .chart`))
        .toHaveAttribute("data-last-value", String(history.at(-1).value))
    })

    test(`Should add live ${metric} values to the chart`, async ({ page }) => {
      const getValue = trackMetric(page, `host_${metric}_metric`)
      await emptyMetricHistory(page, metric)
      await gotoWithRetry(page, "/")

      await expectLiveChart(page, metric, getValue)
    })
  }

  test("Should add a live log line to the logs", async ({ page }) => {
    const line = uniqueName("log")

    // No action of a user writes to the host log, so the line is added to the real connection.
    await page.routeWebSocket(/\/api\/v1\/ws/, (socket) => {
      const server = socket.connectToServer()

      socket.onMessage((message) => {
        server.send(message)
        if (!String(message).includes("logs_subscribe_host")) return

        socket.send(JSON.stringify({
          type: "message",
          event: "host_log",
          data: [{ message: `2026-01-01 00:00:00 ERROR ${line}` }],
        }))
      })
    })
    await gotoWithRetry(page, "/")

    await page.locator('.block.logs .tabs .nav button[name="Error"]').click()
    await expect(page.locator(".block.logs .item:visible", { hasText: line })).toHaveCount(1)
  })
})
