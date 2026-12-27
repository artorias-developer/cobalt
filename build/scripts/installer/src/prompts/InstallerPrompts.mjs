/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import process from "node:process";

import * as clackPrompts from "@clack/prompts";

/**
 * Asks the user the installation questions and checks the answers before they get into the configuration files.
 */
export class InstallerPrompts {
  static IP_ADDRESS_PATTERN = /^\d{1,3}(\.\d{1,3}){3}$/;
  static DOMAIN_PATTERN = /^[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?$/;

  /**
   * Creates the prompts.
   *
   * @param {string} version - Version that is going to be installed.
   * @returns {InstallerPrompts} A new prompts instance.
   */
  constructor(version) {
    this.version = version;
  }

  /**
   * Validates the IP address or domain answer.
   *
   * @param {string|undefined} value - Raw answer.
   * @returns {string|undefined} An error message, or undefined when the value is valid.
   */
  static validateHost(value) {
    const host = (value ?? "").trim();
    if (!host) return "Value cannot be empty";

    if (InstallerPrompts.IP_ADDRESS_PATTERN.test(host)) {
      const isValidAddress = host.split(".").every((octet) => Number(octet) <= 255);
      return isValidAddress ? undefined : "Invalid IP address";
    }

    if (InstallerPrompts.DOMAIN_PATTERN.test(host)) return undefined;

    return "Enter a valid IP or domain (e.g. 203.0.113.10 or example.com)";
  }

  /**
   * Validates the port answer.
   *
   * @param {string|undefined} value - Raw answer.
   * @returns {string|undefined} An error message, or undefined when the value is valid.
   */
  static validatePort(value) {
    const port = (value ?? "").trim();
    if (!/^\d+$/.test(port)) return "Port must be a number";

    const portNumber = Number(port);
    if (portNumber < 1 || portNumber > 65535) return "Port must be between 1 and 65535";

    return undefined;
  }

  /**
   * Prints the cancellation message and exits.
   *
   * @returns {never} The process exits.
   */
  static cancel() {
    clackPrompts.cancel("Installation cancelled.");
    process.exit(0);
  }

  /**
   * Asks every question in order.
   *
   * @returns {Promise<object>} An object with environmentName, host, port (strings) and useBasePath (boolean).
   */
  async ask() {
    clackPrompts.intro(`Cobalt installer ${this.version}`);

    const environmentName = await this.#askEnvironment();
    const host = await this.#askHost(environmentName);
    const port = await this.#askPort();
    const useBasePath = await this.#askBasePath();

    return { environmentName, host: host.trim(), port: port.trim(), useBasePath };
  }

  /**
   * Prints a summary of the chosen configuration.
   *
   * @param {object} answers - Result of {@link InstallerPrompts.ask}.
   * @returns {void} Nothing.
   */
  showSummary(answers) {
    clackPrompts.note(
      [
        `Version:         ${this.version}`,
        `Environment:     ${answers.environmentName}`,
        `Host:            ${answers.host}`,
        `HTTPS port:      ${answers.port}`,
        `Admin base path: ${answers.useBasePath ? "yes" : "no"}`,
      ].join("\n"),
      "Configuration",
    );
  }

  /**
   * Asks for the environment.
   *
   * @returns {Promise<string>} "dev" or "prod".
   */
  async #askEnvironment() {
    const answer = await clackPrompts.select({
      message: "Environment",
      options: [
        { value: "dev", label: "dev", hint: "for local development" },
        { value: "prod", label: "prod", hint: "for VPS / VDS" },
      ],
      initialValue: "prod",
    });
    return this.#unwrap(answer);
  }

  /**
   * Asks for the IP address or domain.
   *
   * @param {string} environmentName - Selected environment, used for the default value.
   * @returns {Promise<string>} The raw answer.
   */
  async #askHost(environmentName) {
    const isDevelopment = environmentName === "dev";
    const answer = await clackPrompts.text({
      message: "IP or domain",
      placeholder: isDevelopment ? "127.0.0.1" : "203.0.113.10 or example.com",
      initialValue: isDevelopment ? "127.0.0.1" : "",
      validate: InstallerPrompts.validateHost,
    });
    return this.#unwrap(answer);
  }

  /**
   * Asks for the HTTPS port.
   *
   * @returns {Promise<string>} The raw answer.
   */
  async #askPort() {
    const answer = await clackPrompts.text({
      message: "HTTPS port",
      placeholder: "443",
      initialValue: "443",
      validate: InstallerPrompts.validatePort,
    });
    return this.#unwrap(answer);
  }

  /**
   * Asks whether to add a random admin base path.
   *
   * @returns {Promise<boolean>} True when a base path should be added.
   */
  async #askBasePath() {
    const answer = await clackPrompts.select({
      message: "Add admin base path?",
      options: [
        { value: true, label: "Yes", hint: "random URL prefix for the admin panel" },
        { value: false, label: "No" },
      ],
      initialValue: true,
    });
    return this.#unwrap(answer);
  }

  /**
   * Returns the answer, or cancels the installation when the user aborted the prompt.
   *
   * @param {any} answer - Value returned by a prompt.
   * @returns {any} The same answer when it was not cancelled.
   */
  #unwrap(answer) {
    if (clackPrompts.isCancel(answer)) InstallerPrompts.cancel();
    return answer;
  }
}