/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IDocumentHelper } from "@/contracts"

/**
 * {@link IDocumentHelper} for the document of the browser.
 */
export class DocumentHelper implements IDocumentHelper {
  /** {@inheritDoc IDocumentHelper.getRootStyle} */
  getRootStyle(key: string): string {
    return getComputedStyle(document.documentElement)
      .getPropertyValue(key)
      .trim()
  }
}