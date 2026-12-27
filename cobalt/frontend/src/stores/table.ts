/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { defineStore } from "pinia"
import { ref } from "vue"

import type { SortState, TableState } from "@/types"

/**
 * Selected rows, sorting, page and search of every table. They live here because several components work with them:
 * the table, its search field and the buttons for the selected rows. Every table has its own ID and forgets
 * its state with {@link useTableStore.clear} when its page is closed.
 */
export const useTableStore = defineStore("table", () => {
  const tables = ref<Map<string, TableState>>(new Map())

  /**
   * Gets the state of a table. A new one has nothing selected and shows the first page without sorting.
   *
   * @param tableId - Table ID.
   * @returns State that can be changed.
   */
  function ensure(tableId: string): TableState {
    if (!tables.value.has(tableId)) {
      tables.value.set(tableId, {
        selected: new Set(),
        selectionVersion: 0,
        sort: null,
        page: 1,
        search: ""
      })
    }

    return tables.value.get(tableId)!
  }

  /**
   * Gets the selected rows of all pages.
   *
   * @param tableId - Table ID.
   * @returns Row IDs.
   */
  function getSelected(tableId: string): Set<string | number> {
    return ensure(tableId).selected
  }

  /**
   * Gets a number that grows with every change of the selection. A `computed` reads it to notice
   * changes inside the same `Set`.
   *
   * @param tableId - Table ID.
   * @returns Number of changes.
   */
  function getSelectionVersion(tableId: string): number {
    return ensure(tableId).selectionVersion
  }

  /**
   * Checks whether a row is selected.
   *
   * @param tableId - Table ID.
   * @param id - Row ID.
   * @returns `true` if it is selected.
   */
  function isSelected(tableId: string, id: string | number): boolean {
    return ensure(tableId).selected.has(id)
  }

  /**
   * Checks whether all given rows are selected.
   *
   * @param tableId - Table ID.
   * @param ids - Row IDs, usually of the current page.
   * @returns `true` if all are selected; `false` for an empty list.
   */
  function isAllSelected(tableId: string, ids: Array<string | number>): boolean {
    if (ids.length === 0) return false
    const selected = ensure(tableId).selected

    return ids.every(id => selected.has(id))
  }

  /**
   * Selects a row, or removes it from the selection if it is selected.
   *
   * @param tableId - Table ID.
   * @param id - Row ID.
   */
  function toggleItemSelection(tableId: string, id: string | number): void {
    const state = ensure(tableId)
    state.selected.has(id) ? state.selected.delete(id) : state.selected.add(id)
    state.selectionVersion++
  }

  /**
   * Selects all given rows, or removes them from the selection if all are selected. Rows of other pages do not change.
   *
   * @param tableId - Table ID.
   * @param ids - Row IDs, usually of the current page.
   */
  function toggleAllSelection(tableId: string, ids: Array<string | number>): void {
    const state = ensure(tableId)
    const allSelected = ids.every(id => state.selected.has(id))
    allSelected
      ? ids.forEach(id => state.selected.delete(id))
      : ids.forEach(id => state.selected.add(id))
    state.selectionVersion++
  }

  /**
   * Removes all rows from the selection.
   *
   * @param tableId - Table ID.
   */
  function clearSelected(tableId: string): void {
    const state = ensure(tableId)
    state.selected.clear()
    state.selectionVersion++
  }

  /**
   * Removes rows from the selection, for example after they were deleted.
   *
   * @param tableId - Table ID.
   * @param ids - Row IDs.
   */
  function removeSelected(tableId: string, ids: Array<string | number>): void {
    const state = ensure(tableId)
    ids.forEach(id => state.selected.delete(id))
    state.selectionVersion++
  }

  /**
   * Gets the sorting of a table.
   *
   * @param tableId - Table ID.
   * @returns Field and direction, or `null` if the user has not chosen any.
   */
  function getSort(tableId: string): SortState | null {
    return ensure(tableId).sort
  }

  /**
   * Changes the sorting after a click on a column. The same column turns the direction around,
   * a new one starts with descending.
   *
   * @param tableId - Table ID.
   * @param field - Field to sort by.
   * @returns The new sorting.
   */
  function toggleSort(tableId: string, field: string): SortState {
    const state = ensure(tableId)

    if (state.sort?.field === field) {
      state.sort = {
        field: field,
        direction: state.sort.direction === "desc" ? "asc" : "desc"
      }
    } else {
      state.sort = {
        field: field,
        direction: "desc"
      }
    }

    return state.sort
  }

  /**
   * Gets the opened page of a table.
   *
   * @param tableId - Table ID.
   * @returns Page number, starts at 1.
   */
  function getPage(tableId: string): number {
    return ensure(tableId).page
  }

  /**
   * Remembers the opened page of a table. It does not load anything.
   *
   * @param tableId - Table ID.
   * @param page - Page number, starts at 1.
   */
  function setPage(tableId: string, page: number): void {
    ensure(tableId).page = page
  }

  /**
   * Gets the search text of a table.
   *
   * @param tableId - Table ID.
   * @returns The text, empty if there is no search.
   */
  function getSearch(tableId: string): string {
    return ensure(tableId).search
  }

  /**
   * Remembers the search text of a table. It does not load anything.
   *
   * @param tableId - Table ID.
   * @param search - The text, empty to stop searching.
   */
  function setSearch(tableId: string, search: string): void {
    ensure(tableId).search = search
  }

  /**
   * Forgets everything about a table.
   *
   * @param tableId - Table ID.
   */
  function clear(tableId: string): void {
    tables.value.delete(tableId)
  }

  return {
    tables,
    getSelected,
    getSelectionVersion,
    isSelected,
    isAllSelected,
    toggleItemSelection,
    toggleAllSelection,
    clearSelected,
    removeSelected,
    getSort,
    toggleSort,
    getPage,
    setPage,
    getSearch,
    setSearch,
    clear
  }
})