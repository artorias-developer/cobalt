/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Access to the styles of the page for code that cannot use CSS, such as the charts drawn on a canvas.
 * Implemented by {@link DocumentHelper}.
 */
export interface IDocumentHelper {
  /**
   * Reads a CSS variable of the current theme from the `:root` element.
   *
   * @param key - Name of the variable with the `--` prefix.
   * @returns Value without surrounding spaces, an empty string if the variable does not exist.
   */
  getRootStyle(key: string): string
}