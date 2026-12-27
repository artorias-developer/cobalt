/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { DocumentHelper } from "@/helpers"
import type { IDocumentHelper } from "@/contracts"

/**
 * Creates the {@link DocumentHelper} of the application. Called once by {@link setupProviders}.
 *
 * @returns The new instance.
 */
export function createDocumentHelper(): IDocumentHelper {
  return new DocumentHelper()
}