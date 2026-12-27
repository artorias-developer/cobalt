/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Parts of one log line. `date` and `level` are `null` when the line does not start with them.
 */
export type ParsedLogParts = {
  date: string | null
  level: string | null
  message: string
}

/**
 * Log entry on the screen. Lines without an own date, such as a traceback, belong to the entry before them.
 */
export type ParsedLog = {
  id: number
  date: string | null
  level: string | null
  lines: string[]
}
