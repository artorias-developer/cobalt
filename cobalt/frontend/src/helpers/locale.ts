/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { ILocaleHelper } from "@/contracts"

/**
 * {@link ILocaleHelper} built on `Intl.DateTimeFormat`. The formatters are created once per timezone, because
 * creating one is much slower than using it. It starts with the timezone of the browser,
 * {@link setupTimezoneWatch} replaces it with the one from the user settings.
 */
export class LocaleHelper implements ILocaleHelper {
  private timezone: string
  private timeFormatter: Intl.DateTimeFormat
  private timeWithSecondsFormatter: Intl.DateTimeFormat
  private dateTimeFormatter: Intl.DateTimeFormat

  constructor() {
    this.timezone = Intl.DateTimeFormat().resolvedOptions().timeZone
    this.timeFormatter = this.createTimeFormatter(this.timezone)
    this.timeWithSecondsFormatter = this.createTimeWithSecondsFormatter(this.timezone)
    this.dateTimeFormatter = this.createDateTimeFormatter(this.timezone)
  }

  /**
   * Converts a UTC±N offset string to a valid IANA timezone name.
   * Intl.DateTimeFormat requires IANA names - Etc/GMT uses inverted sign convention.
   *
   * @param timezone - Timezone string, either UTC±N or a valid IANA name.
   * @returns Valid IANA timezone string.
   */
  private toIANA(timezone: string): string {
    const match = timezone.match(/^UTC([+-])(\d+)$/)

    if (!match) return timezone

    const sign = match[1] as string
    const offset = parseInt(match[2] as string, 10)

    if (offset === 0) return "Etc/GMT"

    const etcSign = sign === "+" ? "-" : "+"

    return `Etc/GMT${etcSign}${offset}`
  }

  /** {@inheritDoc ILocaleHelper.setTimezone} */
  setTimezone(timezone: string): void {
    this.timezone = this.toIANA(timezone)
    this.timeFormatter = this.createTimeFormatter(this.timezone)
    this.timeWithSecondsFormatter = this.createTimeWithSecondsFormatter(this.timezone)
    this.dateTimeFormatter = this.createDateTimeFormatter(this.timezone)
  }

  /**
   * Creates a time formatter for the given timezone.
   *
   * @param timezone - IANA timezone string.
   * @returns Time formatter instance.
   */
  private createTimeFormatter(timezone: string): Intl.DateTimeFormat {
    return new Intl.DateTimeFormat("ru", {
      hour: "2-digit",
      minute: "2-digit",
      timeZone: timezone
    })
  }

  /**
   * Creates a time formatter with seconds for the given timezone.
   *
   * @param timezone - IANA timezone string.
   * @returns Time formatter instance with seconds.
   */
  private createTimeWithSecondsFormatter(timezone: string): Intl.DateTimeFormat {
    return new Intl.DateTimeFormat("ru", {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      timeZone: timezone
    })
  }

  /**
   * Creates a date and time formatter for the given timezone.
   *
   * @param timezone - IANA timezone string.
   * @returns Date and time formatter instance.
   */
  private createDateTimeFormatter(timezone: string): Intl.DateTimeFormat {
    return new Intl.DateTimeFormat("ru", {
      day: "2-digit",
      month: "2-digit",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      timeZone: timezone
    })
  }

  /** {@inheritDoc ILocaleHelper.formatTime} */
  formatTime(dateString: string): string {
    return this.timeFormatter.format(new Date(dateString))
  }

  /** {@inheritDoc ILocaleHelper.formatTimeWithSeconds} */
  formatTimeWithSeconds(dateString: string): string {
    return this.timeWithSecondsFormatter.format(new Date(dateString))
  }

  /** {@inheritDoc ILocaleHelper.formatDateTime} */
  formatDateTime(dateString: string): string {
    return this.dateTimeFormatter.format(new Date(dateString))
  }
}