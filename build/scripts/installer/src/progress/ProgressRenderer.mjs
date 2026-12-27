/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import process from "node:process";

import { TerminalStyle } from "../ui/TerminalStyle.mjs";

/**
 * Draws the state of a {@link ProgressTracker} as one line with a bar and a spinner.
 */
export class ProgressRenderer {
  static BAR_WIDTH = 30;
  static SPINNER_FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"];
  static REFRESH_INTERVAL_MILLISECONDS = 80;

  /**
   * Creates a renderer.
   *
   * @param {ProgressTracker} tracker - Source of percentage and label.
   * @returns {ProgressRenderer} A new renderer instance.
   */
  constructor(tracker) {
    this.tracker = tracker;
    this.timer = null;
    this.frameIndex = 0;
  }

  /**
   * Starts the animated progress line.
   *
   * @returns {void} Nothing.
   */
  start() {
    TerminalStyle.hideCursor();
    this.timer = setInterval(() => this.#draw(), ProgressRenderer.REFRESH_INTERVAL_MILLISECONDS);
    this.#draw();
  }

  /**
   * Stops the animation, clears the line and restores the cursor.
   *
   * @returns {void} Nothing.
   */
  stop() {
    clearInterval(this.timer);
    TerminalStyle.clearLine();
    TerminalStyle.showCursor();
  }

  /**
   * Builds the full progress line for the current state.
   *
   * @param {string} icon - Status icon shown before the bar.
   * @returns {string} The formatted line.
   */
  formatLine(icon) {
    const percentText = String(Math.floor(this.tracker.percent + 1e-9)).padStart(3);
    const label = this.#fitLabel(this.tracker.label);
    return `${TerminalStyle.gutter}${icon}  ${this.#buildBar(this.tracker.percent)} ${percentText}%  ${label}`;
  }

  /**
   * Draws one animation frame.
   *
   * @returns {void} Nothing.
   */
  #draw() {
    const frames = ProgressRenderer.SPINNER_FRAMES;
    const icon = TerminalStyle.cyan(frames[this.frameIndex++ % frames.length]);
    TerminalStyle.clearLine();
    process.stdout.write(this.formatLine(icon));
  }

  /**
   * Builds the bar graphic.
   *
   * @param {number} percent - Completion percentage.
   * @returns {string} The styled bar.
   */
  #buildBar(percent) {
    const filledCount = Math.round((ProgressRenderer.BAR_WIDTH * percent) / 100);
    const emptyCount = ProgressRenderer.BAR_WIDTH - filledCount;
    return TerminalStyle.cyan("█".repeat(filledCount)) + TerminalStyle.gray("░".repeat(emptyCount));
  }

  /**
   * Truncates a label so the line fits the terminal width.
   *
   * @param {string} label - Label to fit.
   * @returns {string} The original or truncated label.
   */
  #fitLabel(label) {
    const columnCount = process.stdout.columns || 80;
    const availableWidth = Math.max(10, columnCount - (3 + 3 + ProgressRenderer.BAR_WIDTH + 7));
    return label.length > availableWidth ? `${label.slice(0, availableWidth - 1)}…` : label;
  }
}