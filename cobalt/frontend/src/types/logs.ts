/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

export type ParsedLogParts = {
  date: string | null
  level: string | null
  message: string
}

export type ParsedLog = {
  id: number
  date: string | null
  level: string | null
  lines: string[]
}
