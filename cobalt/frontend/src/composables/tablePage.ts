/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { useI18n } from "vue-i18n"
import { computed, onUnmounted, ref } from "vue"
import type { Ref } from "vue"
import { useNotification } from "@kyvg/vue3-notification"

import { useTableStore } from "@/stores"
import { getErrorMessage, getErrorStatus } from "@/helpers"
import type { SortState } from "@/types"

/**
 * Query of a page. The sort field is a column of {@link Table}, the component narrows it to the fields of its endpoint.
 */
interface TablePageQuery {
  page: number
  search?: string
  sort_field?: string
  sort_direction?: SortState["direction"]
}

/**
 * What {@link useTablePage} has to know about its component.
 */
interface TablePageOptions<Page> {
  /** ID of the table in {@link useTableStore}. */
  tableId: string
  /** Beginning of the keys with the messages: `fetch`, `delete` and `deleteSelected`. */
  translationPrefix: string
  /** Loads one page. */
  getPage: (query: TablePageQuery) => Promise<Page>
  /** Deletes one row. */
  deleteOne: (id: number) => Promise<unknown>
  /** Deletes several rows in one request. */
  deleteMany: (ids: number[]) => Promise<unknown>
  /** Called with the IDs of the deleted rows. */
  onDeleted?: (ids: number[]) => void
}

/**
 * Page of a table whose rows come from the backend: loading, paging, sorting, search and deletion. The page number,
 * the search and the sorting are kept in {@link useTableStore} until the component is closed.
 *
 * @param options - See {@link TablePageOptions}.
 * @returns The page and the handlers of the table.
 */
export function useTablePage<Page>(options: TablePageOptions<Page>) {
  const { tableId, translationPrefix, getPage, deleteOne, deleteMany, onDeleted } = options

  const tableStore = useTableStore()
  const { notify } = useNotification()
  const { t } = useI18n()

  const pageData = ref(null) as Ref<Page | null>

  let lastRequestNumber = 0

  /**
   * Loads the page. Answers can come in another order than the requests, so only the answer of the last request is used.
   */
  async function fetchPage(): Promise<void> {
    const requestNumber = ++lastRequestNumber
    const sort = tableStore.getSort(tableId)
    const page = tableStore.getPage(tableId)
    const search = tableStore.getSearch(tableId)

    try {
      const loadedPage = await getPage({
        page: page,
        search: search || undefined,
        sort_field: sort?.field,
        sort_direction: sort?.direction
      })

      if (requestNumber === lastRequestNumber) pageData.value = loadedPage
    } catch (error: unknown) {
      if (requestNumber !== lastRequestNumber) return

      // The last page disappears when all its rows are deleted.
      if (getErrorStatus(error) === 404 && page > 1) {
        tableStore.setPage(tableId, page - 1)
        return fetchPage()
      }

      notify({
        type: "error",
        text: getErrorMessage(error, t(`${translationPrefix}.fetch.error`))
      })
      pageData.value = null
    }
  }

  /**
   * Opens another page of the table.
   *
   * @param page - Page number, starts at 1.
   */
  function handlePageChange(page: number): void {
    tableStore.setPage(tableId, page)
    fetchPage()
  }

  /**
   * Loads the rows again. {@link Table} has already put the new sorting into the store.
   */
  function handleSortChange(): void {
    fetchPage()
  }

  /**
   * Loads the rows again from the first page, the current one may not exist in the found rows.
   */
  function handleSearchChange(): void {
    tableStore.setPage(tableId, 1)
    fetchPage()
  }

  /**
   * Deletes a row and loads the page again.
   *
   * @param id - ID of the row.
   */
  async function deleteRow(id: number): Promise<void> {
    try {
      await deleteOne(id)

      notify({
        type: "success",
        text: t(`${translationPrefix}.delete.success`)
      })

      onDeleted?.([id])
      tableStore.removeSelected(tableId, [id])
      fetchPage()
    } catch (error: unknown) {
      notify({
        type: "error",
        text: getErrorMessage(error, t(`${translationPrefix}.delete.error`))
      })
    }
  }

  /**
   * Deletes the selected rows of all pages in one request and loads the page again.
   */
  async function deleteSelected(): Promise<void> {
    const selected = [...tableStore.getSelected(tableId)] as number[]

    try {
      await deleteMany(selected)

      notify({
        type: "success",
        text: t(`${translationPrefix}.deleteSelected.success`)
      })

      onDeleted?.(selected)
      tableStore.clearSelected(tableId)
      fetchPage()
    } catch (error: unknown) {
      notify({
        type: "error",
        text: getErrorMessage(error, t(`${translationPrefix}.deleteSelected.error`))
      })
    }
  }

  /**
   * Checks whether rows are selected. It reads the selection version, because changes inside a `Set` are not noticed,
   * see {@link useTableStore.getSelectionVersion}.
   *
   * @returns `true` if at least one row of any page is selected.
   */
  const hasSelected = computed((): boolean => {
    void tableStore.getSelectionVersion(tableId)
    return tableStore.getSelected(tableId).size > 0
  })

  onUnmounted(() => {
    // An answer that comes later must not bring the state of the table back.
    lastRequestNumber++
    tableStore.clear(tableId)
  })

  return {
    pageData,
    hasSelected,
    fetchPage,
    handlePageChange,
    handleSortChange,
    handleSearchChange,
    deleteRow,
    deleteSelected
  }
}
