/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { Locator, Page, Response } from "@playwright/test"
import { expect } from "@playwright/test"
import { clickAndWaitForApi, waitForApi } from "./api.js"

type TableKind = "roles" | "users" | "servers"

/**
 * Finds the row of an entity by its ID, so neither the order nor the language of the table matters.
 *
 * @param page - Playwright page instance.
 * @param id - Entity ID.
 * @returns locator of the row.
 */
export function getTableRow(page: Page, id: number): Locator {
  return page.locator(`.table tbody tr[data-row-id="${id}"]`)
}

/**
 * Expects exactly these rows in this order. It waits, because the rows are drawn after the response.
 *
 * @param page - Playwright page instance.
 * @param ids - Entity IDs from top to bottom.
 */
export async function expectTableRows(page: Page, ids: number[]): Promise<void> {
  await expect.poll(
    () => page.locator(".table tbody tr").evaluateAll(
      (rows) => rows.map((row) => Number(row.getAttribute("data-row-id"))),
    ),
  ).toEqual(ids)
}

/**
 * Narrows the table down to the entities with the given text in the name.
 *
 * @param page - Playwright page instance.
 * @param kind - Table to search in.
 * @param search - Text to search for.
 * @returns the API response for the search request.
 */
export async function searchTable(page: Page, kind: TableKind, search: string): Promise<Response> {
  await page.locator('input[name="search-input"]').fill(search)

  return clickAndWaitForApi(
    page,
    'button[name="search-submit"]',
    new RegExp(`/${kind}/\\?.*search=${search}`),
    "GET",
  )
}

/**
 * Clicks the header of a column. The first click sorts from the last value to the first, the next one turns it around.
 *
 * @param page - Playwright page instance.
 * @param kind - Table to sort.
 * @param column - Field shown in the column (`data-sort-field`).
 * @param direction - Expected direction after the click.
 */
export async function sortTable(
  page: Page,
  kind: TableKind,
  column: string,
  direction: "asc" | "desc",
): Promise<void> {
  const response = await clickAndWaitForApi(
    page,
    `.table th[data-sort-field="${column}"]`,
    new RegExp(`/${kind}/\\?.*sort_direction=${direction}`),
    "GET",
  )
  expect(response.status()).toBe(200)

  await expect(page.locator(`.table th[data-sort-field="${column}"]`)).toHaveClass(new RegExp(`sort-${direction}`))
}

/**
 * Opens the next or the previous page of the table.
 *
 * @param page - Playwright page instance.
 * @param kind - Table to page through.
 * @param button - Button to click.
 * @param number - Number of the page that must be open afterwards.
 */
export async function openTablePage(
  page: Page,
  kind: TableKind,
  button: "page-next" | "page-prev",
  number: number,
): Promise<void> {
  const response = await clickAndWaitForApi(
    page,
    `.table .pagination button[name="${button}"]`,
    new RegExp(`/${kind}/\\?`),
    "GET",
  )
  expect(response.status()).toBe(200)

  await expectTablePage(page, number)
}

/**
 * Expects the number of the open page.
 *
 * @param page - Playwright page instance.
 * @param number - Page number, starts at 1.
 */
export async function expectTablePage(page: Page, number: number): Promise<void> {
  await expect(page.locator(`.table .pagination .page[data-page="${number}"]`)).toBeVisible()
}

/**
 * Selects rows with their checkboxes, deletes them with the button under the table and confirms it.
 *
 * @param page - Playwright page instance.
 * @param kind - Table with the rows.
 * @param ids - IDs of the entities to delete.
 * @returns the API response for the delete request.
 */
export async function deleteTableRows(page: Page, kind: TableKind, ids: number[]): Promise<Response> {
  const deleteButton = page.locator(`button[name="${kind}-delete-popup"]`)
  await expect(deleteButton).toHaveCount(0)

  for (const id of ids) {
    await getTableRow(page, id).locator("input.checkbox").check()
  }
  await deleteButton.click()

  const responsePromise = waitForApi(page, new RegExp(`/${kind}/batch`), "DELETE")
  await page.locator('button[name="confirm"]').click()
  return responsePromise
}
