/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Languages of the interface, the values are the file names of the locales.
 */
export enum LanguageEnum {
  EN = "en",
  RU = "ru",
  UK = "uk",
}

/**
 * Themes, the values are used in the `data-theme` attribute of the page.
 */
export enum ThemeEnum {
  COBALT_DARK = "cobalt_dark",
  COBALT_LIGHT ="cobalt_light"
}

/**
 * Timezones a user can choose. {@link LocaleHelper} turns them into names the browser knows.
 */
export enum TimezoneEnum {
  UTC_MINUS_12 = "UTC-12",
  UTC_MINUS_11 = "UTC-11",
  UTC_MINUS_10 = "UTC-10",
  UTC_MINUS_9 = "UTC-9",
  UTC_MINUS_8 = "UTC-8",
  UTC_MINUS_7 = "UTC-7",
  UTC_MINUS_6 = "UTC-6",
  UTC_MINUS_5 = "UTC-5",
  UTC_MINUS_4 = "UTC-4",
  UTC_MINUS_3 = "UTC-3",
  UTC_MINUS_2 = "UTC-2",
  UTC_MINUS_1 = "UTC-1",
  UTC = "UTC",
  UTC_PLUS_1 = "UTC+1",
  UTC_PLUS_2 = "UTC+2",
  UTC_PLUS_3 = "UTC+3",
  UTC_PLUS_4 = "UTC+4",
  UTC_PLUS_5 = "UTC+5",
  UTC_PLUS_6 = "UTC+6",
  UTC_PLUS_7 = "UTC+7",
  UTC_PLUS_8 = "UTC+8",
  UTC_PLUS_9 = "UTC+9",
  UTC_PLUS_10 = "UTC+10",
  UTC_PLUS_11 = "UTC+11",
  UTC_PLUS_12 = "UTC+12"
}