/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import process from "node:process";

/**
 * Terminal styling helpers: colors, cursor control and ANSI stripping.
 */
export class TerminalStyle {
  static ESCAPE_SEQUENCE = "\x1b[";

  /**
   * Wraps text in an ANSI color sequence.
   *
   * @param {number} colorCode - ANSI SGR code to apply.
   * @param {string} text - Text to colorize.
   * @returns {string} The colorized text.
   */
  static paint(colorCode, text) {
    return `${TerminalStyle.ESCAPE_SEQUENCE}${colorCode}m${text}${TerminalStyle.ESCAPE_SEQUENCE}0m`;
  }

  /**
   * Colors text cyan.
   *
   * @param {string} text - Text to colorize.
   * @returns {string} The cyan text.
   */
  static cyan(text) {
    return TerminalStyle.paint(36, text);
  }

  /**
   * Colors text green.
   *
   * @param {string} text - Text to colorize.
   * @returns {string} The green text.
   */
  static green(text) {
    return TerminalStyle.paint(32, text);
  }

  /**
   * Colors text red.
   *
   * @param {string} text - Text to colorize.
   * @returns {string} The red text.
   */
  static red(text) {
    return TerminalStyle.paint(31, text);
  }

  /**
   * Colors text gray.
   *
   * @param {string} text - Text to colorize.
   * @returns {string} The gray text.
   */
  static gray(text) {
    return TerminalStyle.paint(90, text);
  }

  /**
   * Dims text.
   *
   * @param {string} text - Text to dim.
   * @returns {string} The dimmed text.
   */
  static dim(text) {
    return TerminalStyle.paint(2, text);
  }

  /**
   * Left gutter that visually joins custom output with the prompt flow.
   *
   * @returns {string} The styled gutter prefix.
   */
  static get gutter() {
    return `${TerminalStyle.gray("│")}  `;
  }

  /**
   * Removes ANSI escape sequences from text.
   *
   * @param {string} text - Text that may contain escape sequences.
   * @returns {string} The plain text.
   */
  static stripAnsi(text) {
    return text.replace(/\x1b\[[0-9;?]*[A-Za-z]/g, "");
  }

  /**
   * Hides the terminal cursor.
   *
   * @returns {void} Nothing.
   */
  static hideCursor() {
    process.stdout.write(`${TerminalStyle.ESCAPE_SEQUENCE}?25l`);
  }

  /**
   * Shows the terminal cursor.
   *
   * @returns {void} Nothing.
   */
  static showCursor() {
    process.stdout.write(`${TerminalStyle.ESCAPE_SEQUENCE}?25h`);
  }

  /**
   * Clears the current terminal line and returns the cursor to its start.
   *
   * @returns {void} Nothing.
   */
  static clearLine() {
    process.stdout.write(`\r${TerminalStyle.ESCAPE_SEQUENCE}2K`);
  }
}