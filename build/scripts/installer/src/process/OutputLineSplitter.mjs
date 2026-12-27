/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Splits a stream of output chunks into complete lines. A chunk may end in the middle of a line,
 * the rest waits for the next {@link OutputLineSplitter.push}.
 */
export class OutputLineSplitter {
  /**
   * Creates an empty splitter.
   *
   * @returns {OutputLineSplitter} A new splitter instance.
   */
  constructor() {
    this.pendingText = "";
  }

  /**
   * Adds a chunk and returns every line that is now complete.
   *
   * @param {Buffer|string} chunk - Raw output chunk.
   * @returns {string[]} Completed lines (without line terminators).
   */
  push(chunk) {
    this.pendingText += chunk.toString();
    const lines = this.pendingText.split(/\r\n|\n|\r/);
    this.pendingText = lines.pop();
    return lines;
  }

  /**
   * Returns and clears the trailing incomplete line.
   *
   * @returns {string} The remaining text (may be empty).
   */
  flush() {
    const remainingText = this.pendingText;
    this.pendingText = "";
    return remainingText;
  }
}