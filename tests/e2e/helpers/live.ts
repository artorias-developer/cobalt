/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { Page } from "@playwright/test"
import { expect } from "@playwright/test"

/**
 * Remembers the newest live value of a metric. Call it before the page is opened, otherwise the connection is missed.
 *
 * @param page - Playwright page instance.
 * @param event - Name of the WebSocket event, for example `host_cpu_metric`.
 * @returns function that gives the newest value, or `undefined` while there is none.
 */
export function trackMetric(page: Page, event: string): () => number | undefined {
  let value: number | undefined

  page.on("websocket", (socket) => {
    socket.on("framereceived", ({ payload }) => {
      const message = JSON.parse(String(payload))
      if (message.event === event) value = message.data.value
    })
  })

  return () => value
}

/**
 * Answers the request for the metric history with an empty list, so every value on the chart has to be a live one.
 *
 * @param page - Playwright page instance.
 * @param metric - Metric to hide the history of.
 */
export async function emptyMetricHistory(page: Page, metric: "cpu" | "ram"): Promise<void> {
  await page.route(new RegExp(`/metrics/.*${metric}/all`), (route) => route.fulfill({ json: [] }))
}

/**
 * Expects the chart to show the newest live value.
 *
 * @param page - Playwright page instance.
 * @param metric - Metric of the chart.
 * @param getValue - Result of {@link trackMetric}.
 */
export async function expectLiveChart(
  page: Page,
  metric: "cpu" | "ram",
  getValue: () => number | undefined,
): Promise<void> {
  const chart = page.locator(`.block.${metric} .chart`)

  await expect(async () => {
    const value = getValue()
    expect(value).toBeDefined()
    expect(await chart.getAttribute("data-last-value", { timeout: 1_000 })).toBe(String(value))
  }).toPass({ timeout: 20_000 })
}
