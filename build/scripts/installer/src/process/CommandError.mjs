/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Error thrown by {@link CommandRunner.run} when an external command fails. It carries the exit code the installer ends
 * with and the last lines of output for the report.
 */
export class CommandError extends Error {
  /**
   * Creates a command error.
   *
   * @param {string} message - Human-readable description.
   * @param {number} exitCode - Exit code of the failed command.
   * @param {string[]} outputTail - Last lines of command output.
   * @returns {CommandError} A new error instance.
   */
  constructor(message, exitCode = 1, outputTail = []) {
    super(message);
    this.exitCode = exitCode;
    this.outputTail = outputTail;
  }
}