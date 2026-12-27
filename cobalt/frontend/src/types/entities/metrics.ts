/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * CPU or memory usage in percent at one moment.
 */
export interface MetricEntity {
  value: number
  date: string
}

/**
 * Disk space of the host. It is checked on a schedule, `last_check` and `next_check` tell when.
 */
export interface DiskMetricsEntity {
  free: number
  total: number
  last_check: string
  next_check: string
}