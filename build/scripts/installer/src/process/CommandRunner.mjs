/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { spawn } from "node:child_process";
import process from "node:process";

import { CommandError } from "./CommandError.mjs";
import { OutputLineSplitter } from "./OutputLineSplitter.mjs";
import { TerminalStyle } from "../ui/TerminalStyle.mjs";

/**
 * Runs external commands, writes their output to the log and reports the lines to a handler. The installer starts every
 * command through it, so an interrupt can stop all of them with {@link CommandRunner.terminateAll}.
 */
export class CommandRunner {
  static MAXIMUM_TAIL_LENGTH = 30;
  static HIDDEN_OUTPUT_NOTICE = "[output hidden: it may contain secrets]";

  /**
   * Creates a runner that writes all output to a log stream.
   *
   * @param {WriteStream} logStream - Destination for the full command output.
   * @returns {CommandRunner} A new runner instance.
   */
  constructor(logStream) {
    this.logStream = logStream;
    this.outputTail = [];
    this.activeProcesses = new Set();
    this.isRoot = typeof process.getuid === "function" && process.getuid() === 0;
  }

  /**
   * Runs a command and resolves when it exits successfully, otherwise it rejects with {@link CommandError}.
   * @param {string} command - Executable to run.
   * @param {string[]} commandArguments - Arguments passed to the executable.
   * @param {object} options - elevated (boolean), standardInput (string), environment (object), captureOutput (boolean),
   *   hideOutput (boolean, keeps the output out of the log, the error tail and onLine), onLine (function).
   * @returns {Promise<string>} Captured standard output when captureOutput is set, otherwise an empty string.
   */
  run(command, commandArguments = [], options = {}) {
    const {
      elevated = false,
      standardInput,
      environment,
      captureOutput = false,
      hideOutput = false,
      onLine,
    } = options;
    const invocation = this.#buildInvocation(command, commandArguments, elevated);

    this.logStream.write(`\n$ ${[invocation.file, ...invocation.argumentList].join(" ")}\n`);
    if (hideOutput) this.logStream.write(`${CommandRunner.HIDDEN_OUTPUT_NOTICE}\n`);

    return new Promise((resolve, reject) => {
      const lineSplitter = new OutputLineSplitter();
      let capturedOutput = "";
      let isSettled = false;

      const childProcess = spawn(invocation.file, invocation.argumentList, {
        stdio: [standardInput !== undefined ? "pipe" : "ignore", "pipe", "pipe"],
        env: { ...process.env, DEBIAN_FRONTEND: "noninteractive", NO_COLOR: "1", ...environment },
      });
      this.activeProcesses.add(childProcess);

      const handleChunk = (chunk) => {
        if (hideOutput) return;

        this.logStream.write(chunk);
        lineSplitter.push(chunk).forEach((line) => this.#handleLine(line, onLine));
      };

      const settle = (callback) => {
        if (isSettled) return;
        isSettled = true;
        this.activeProcesses.delete(childProcess);
        this.#handleLine(lineSplitter.flush(), onLine);
        callback();
      };

      childProcess.stdout.on("data", (chunk) => {
        if (captureOutput) capturedOutput += chunk.toString();
        handleChunk(chunk);
      });
      childProcess.stderr.on("data", handleChunk);

      childProcess.on("error", (error) =>
        settle(() =>
          reject(new CommandError(`Failed to run ${command}: ${error.message}`, 1, [...this.outputTail])),
        ),
      );

      childProcess.on("close", (exitCode) =>
        settle(() => {
          if (exitCode === 0) {
            resolve(capturedOutput);
          } else {
            reject(new CommandError(`${command} exited with code ${exitCode}`, exitCode ?? 1, [...this.outputTail]));
          }
        }),
      );

      if (standardInput !== undefined) childProcess.stdin.end(standardInput);
    });
  }

  /**
   * Terminates every command that is still running.
   *
   * @returns {void} Nothing.
   */
  terminateAll() {
    for (const childProcess of this.activeProcesses) childProcess.kill("SIGTERM");
  }

  /**
   * Builds the real executable and arguments, adding non-interactive sudo when needed.
   *
   * @param {string} command - Requested executable.
   * @param {string[]} commandArguments - Requested arguments.
   * @param {boolean} elevated - Whether the command needs administrator rights.
   * @returns {object} An object with file (string) and argumentList (string[]).
   */
  #buildInvocation(command, commandArguments, elevated) {
    if (elevated && !this.isRoot) {
      return { file: "sudo", argumentList: ["-n", command, ...commandArguments] };
    }
    return { file: command, argumentList: commandArguments };
  }

  /**
   * Cleans a raw output line, stores it in the tail and forwards it to the handler.
   *
   * @param {string} rawLine - Raw output line.
   * @param {function|undefined} onLine - Optional handler receiving the cleaned line.
   * @returns {void} Nothing.
   */
  #handleLine(rawLine, onLine) {
    const line = TerminalStyle.stripAnsi(rawLine).trim();
    if (!line) return;

    this.outputTail.push(line);
    if (this.outputTail.length > CommandRunner.MAXIMUM_TAIL_LENGTH) this.outputTail.shift();

    if (onLine) onLine(line);
  }
}