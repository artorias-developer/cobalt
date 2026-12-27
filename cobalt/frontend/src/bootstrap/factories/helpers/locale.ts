/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { LocaleHelper } from "@/helpers"
import type { ILocaleHelper } from "@/contracts"

/**
 * Creates the {@link LocaleHelper} of the application. Called once by {@link setupProviders}.
 *
 * @returns The new instance.
 */
export function createLocaleHelper(): ILocaleHelper {
  return new LocaleHelper()
}