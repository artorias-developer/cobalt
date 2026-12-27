/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Formats dates in the timezone chosen in the user settings. Implemented by {@link LocaleHelper}.
 */
export interface ILocaleHelper {
  /**
   * Changes the timezone of all following results. Texts that are already on the page do not change.
   *
   * @param timezone - Value from the user settings (`UTC+3`) or an IANA name (`Europe/Kyiv`).
   */
  setTimezone(timezone: string): void

  /**
   * Formats the time of a date as `HH:mm`.
   *
   * @param dateString - ISO date from the backend, or any string `Date` can parse.
   * @returns Time in the current timezone.
   */
  formatTime(dateString: string): string

  /**
   * Formats the time of a date as `HH:mm:ss`.
   *
   * @param dateString - ISO date from the backend, or any string `Date` can parse.
   * @returns Time in the current timezone.
   */
  formatTimeWithSeconds(dateString: string): string

  /**
   * Formats a date as `DD.MM.YYYY, HH:mm`.
   *
   * @param dateString - ISO date from the backend, or any string `Date` can parse.
   * @returns Date and time in the current timezone.
   */
  formatDateTime(dateString: string): string
}