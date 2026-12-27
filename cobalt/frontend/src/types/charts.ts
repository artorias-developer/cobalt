/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Point of a load chart: a time that is already formatted and a value in percent.
 */
export type ChartPoint = {
  date: string
  value: number
}

/**
 * Metric that {@link ChartUsage} shows.
 */
export type UsageMetric = "cpu" | "ram"
