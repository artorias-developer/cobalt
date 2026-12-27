/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { parseEnv } from "node:util";

/**
 * Generates the `.env` files and `alembic.ini` from their templates and fills in random secrets.
 */
export class ConfigGenerator {
  static PHASE_ID = "configs";
  static ADMIN_PASSWORD_BYTE_COUNT = 12;

  /**
   * Creates a generator.
   *
   * @param {ProgressTracker} tracker - Progress tracker.
   * @param {string} environmentName - "dev" or "prod".
   * @param {string} host - IP address or domain.
   * @param {boolean} useBasePath - Whether to generate a random admin base path.
   * @param {string} repositoryRoot - Absolute path of the repository root.
   * @returns {SslGenerator} A new generator instance.
   */
  constructor(tracker, environmentName, host, useBasePath, repositoryRoot) {
    this.tracker = tracker;
    this.environmentName = environmentName;
    this.host = host;
    this.useBasePath = useBasePath;
    this.repositoryRoot = repositoryRoot;
  }

  /**
   * Generates all configuration files. Secrets of an existing installation are kept: the database volume and the
   * password hashes depend on them.
   * @returns {Promise<object>} An object with appBasePath (string, empty when disabled), isExistingInstallation (boolean)
   *   and adminPassword (string, or null when the installation is older than the generated admin password).
   */
  async generate() {
    const sourceDirectory = path.join(this.repositoryRoot, "build", this.environmentName);
    const outputDirectory = path.join(this.repositoryRoot, "generated", this.environmentName, "build");
    const existingBackend = this.#readEnvironmentFile("backend", outputDirectory);
    const existingNginx = this.#readEnvironmentFile("nginx", outputDirectory);
    const isExistingInstallation = Boolean(existingBackend.APP_PEPPER);

    const appBasePath = this.useBasePath ? existingNginx.APP_BASE_URL || this.#generateSecret(16) : "";
    const adminPassword =
      existingBackend.APP_ADMIN_PASSWORD || this.#generateSecret(ConfigGenerator.ADMIN_PASSWORD_BYTE_COUNT);
    const isAdminPasswordKnown = !isExistingInstallation || Boolean(existingBackend.APP_ADMIN_PASSWORD);
    const serviceReplacements = this.#buildServiceReplacements(appBasePath, adminPassword, existingBackend);

    this.tracker.setTotal(ConfigGenerator.PHASE_ID, Object.keys(serviceReplacements).length + 1);

    for (const [serviceName, replacements] of Object.entries(serviceReplacements)) {
      this.tracker.detail = `${serviceName}/.env`;
      this.#generateEnvironmentFile(serviceName, replacements, sourceDirectory, outputDirectory);
      this.tracker.advance(ConfigGenerator.PHASE_ID);
    }

    this.tracker.detail = "alembic.ini";
    this.#generateAlembicConfiguration(serviceReplacements.backend);
    this.tracker.advance(ConfigGenerator.PHASE_ID);

    return {
      appBasePath,
      isExistingInstallation,
      adminPassword: isAdminPasswordKnown ? adminPassword : null,
    };
  }

  /**
   * Generates a random hexadecimal secret.
   *
   * @param {number} byteCount - Number of random bytes.
   * @returns {string} The hexadecimal secret.
   */
  #generateSecret(byteCount) {
    return crypto.randomBytes(byteCount).toString("hex");
  }

  /**
   * Reads the variables of an already generated service `.env` file.
   * @param {string} serviceName - Service name.
   * @param {string} outputDirectory - Directory with generated files.
   * @returns {object} Map of variable name to value, empty when the file does not exist.
   */
  #readEnvironmentFile(serviceName, outputDirectory) {
    const environmentPath = path.join(outputDirectory, serviceName, ".env");

    if (!fs.existsSync(environmentPath)) return {};

    return parseEnv(fs.readFileSync(environmentPath, "utf8"));
  }

  /**
   * Builds the placeholder replacements for each service.
   *
   * @param {string} appBasePath - Admin base path (may be empty).
   * @param {string} adminPassword - Password of the admin user created on the first start.
   * @param {object} existingBackend - Variables of the existing backend .env file (may be empty).
   * @returns {object} Map of service name to a list of [placeholder, value] pairs.
   */
  #buildServiceReplacements(appBasePath, adminPassword, existingBackend) {
    const pepper = existingBackend.APP_PEPPER || this.#generateSecret(32);
    const postgresPassword = existingBackend.POSTGRES_PASSWORD || this.#generateSecret(24);
    const redisPassword = existingBackend.REDIS_PASSWORD || this.#generateSecret(24);

    return {
      backend: [
        ["{{pepper}}", pepper],
        ["{{admin_password}}", adminPassword],
        ["{{postgres_password}}", postgresPassword],
        ["{{redis_password}}", redisPassword],
        ["{{domain}}", this.host],
      ],
      postgres: [["{{postgres_password}}", postgresPassword]],
      redis: [["{{redis_password}}", redisPassword]],
      nginx: [
        ["{{domain}}", this.host],
        ["{{base_url}}", appBasePath],
      ],
      frontend: [
        ["{{domain}}", this.host],
        ["{{base_url}}", appBasePath],
      ],
    };
  }

  /**
   * Renders one service .env file from its template.
   *
   * @param {string} serviceName - Service name.
   * @param {string[][]} replacements - List of [placeholder, value] pairs.
   * @param {string} sourceDirectory - Directory with .env.example templates.
   * @param {string} outputDirectory - Directory for generated files.
   * @returns {void} Nothing.
   */
  #generateEnvironmentFile(serviceName, replacements, sourceDirectory, outputDirectory) {
    const sourcePath = path.join(sourceDirectory, serviceName, ".env.example");
    const destinationPath = path.join(outputDirectory, serviceName, ".env");

    if (!fs.existsSync(sourcePath)) throw new Error(`File not found: ${sourcePath}`);

    fs.mkdirSync(path.dirname(destinationPath), { recursive: true });
    fs.writeFileSync(destinationPath, this.#substitute(fs.readFileSync(sourcePath, "utf8"), replacements));
    if (this.environmentName === "prod") fs.chmodSync(destinationPath, 0o600);
  }

  /**
   * Renders cobalt/backend/alembic.ini from build/shared/backend/alembic.ini.example.
   *
   * @param {string[][]} replacements - List of [placeholder, value] pairs.
   * @returns {void} Nothing.
   */
  #generateAlembicConfiguration(replacements) {
    const sourcePath = path.join(this.repositoryRoot, "build", "shared", "backend", "alembic.ini.example");
    const destinationPath = path.join(this.repositoryRoot, "cobalt", "backend", "alembic.ini");

    if (!fs.existsSync(sourcePath)) throw new Error(`File not found: ${sourcePath}`);

    fs.writeFileSync(destinationPath, this.#substitute(fs.readFileSync(sourcePath, "utf8"), replacements));
  }

  /**
   * Replaces the first occurrence of each placeholder on every line.
   *
   * @param {string} text - Template text.
   * @param {string[][]} replacements - List of [placeholder, value] pairs.
   * @returns {string} The rendered text.
   */
  #substitute(text, replacements) {
    return text
      .split("\n")
      .map((line) => {
        let renderedLine = line;
        for (const [placeholder, value] of replacements) {
          renderedLine = renderedLine.replace(placeholder, () => value);
        }
        return renderedLine;
      })
      .join("\n");
  }
}