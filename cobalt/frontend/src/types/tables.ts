/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { Color, FileType, ServerStateEnum, SortDirection } from "@/types"

/**
 * Size of the icon in an `icon-text` column.
 */
export type TableIconSize = "small" | "medium"

/**
 * Title of a column.
 */
export type TableColumnLabel = {
  value: string
  highlighted?: boolean
}

/**
 * Sorting of a column. `field` is the field the backend sorts by when it differs from the shown one,
 * `default` is not read by the table yet.
 */
export type TableColumnSorting = {
  sortable: boolean
  default?: boolean
  field?: string
}

/**
 * Row of {@link Table}. The cells are found by {@link TableColumn} `field`.
 */
export type TableRow = {
  id: string | number
  [field: string]: string | number | boolean | null | undefined
}

/**
 * Row of something from the database, its ID is always a number.
 */
export type EntityTableRow = TableRow & {
  id: number
}

/**
 * Row of the server list, the state decides which actions it has.
 */
export type ServerTableRow = EntityTableRow & {
  state: ServerStateEnum
}

/**
 * Row of the file list, its ID is the path.
 */
export type FileTableRow = TableRow & {
  name: string
  path: string
  type: FileType
}

/**
 * Column of {@link Table}. `type` chooses the look of the cell and with it the possible `params`;
 * `action` runs after a click on the cell.
 */
export type TableColumn<Row extends TableRow = TableRow> =
  | {
    field: string
    type: "text"
    params: {
      label: TableColumnLabel
      sorting?: TableColumnSorting
      action?: (row: Row) => void
    }
  }
  | {
    field: string
    type: "tag"
    params: {
      label: TableColumnLabel
      color?: Color
      sorting?: TableColumnSorting
      action?: (row: Row) => void
    }
  }
  | {
    field: string
    type: "icon-text"
    params: {
      label: TableColumnLabel
      iconField: string
      iconSize: TableIconSize
      sorting?: TableColumnSorting
      action?: (row: Row) => void
    }
  }

/**
 * Sorting chosen in a table.
 */
export type SortState = {
  field: string
  direction: SortDirection
}

/**
 * State of one table in {@link useTableStore}. `selectionVersion` grows with every change of `selected`,
 * because a change inside a `Set` is not noticed otherwise.
 */
export type TableState = {
  selected: Set<string | number>
  selectionVersion: number
  sort: SortState | null
  page: number
  search: string
}