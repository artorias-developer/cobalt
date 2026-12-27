/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Accent colors every theme defines as `--color-<name>` variables.
 */
export type Color = "gray" | "red" | "blue" | "green" | "yellow"
/**
 * Direction of sorting, the names are the ones of the API.
 */
export type SortDirection = "asc" | "desc"
/**
 * Kind of an entry in the file list.
 */
export type FileType = "file" | "directory"

/**
 * Small label, `class` sets its color. One without a `label` is not shown.
 */
export type Tag = {
  label?: string
  class?: string
}

/**
 * How a file is shown: its icon and, for a text file, the highlighting of the editor.
 */
export interface FileTypeEntry {
  icon: string
  language?: string
}