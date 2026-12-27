/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import fs from "node:fs";
import path from "node:path";

/**
 * Generates a self-signed certificate for the selected host. Browsers warn about it until the user installs an own one.
 */
export class SslGenerator {
  static PHASE_ID = "ssl";

  /**
   * Creates a generator.
   *
   * @param {CommandRunner} runner - Command runner.
   * @param {ProgressTracker} tracker - Progress tracker.
   * @param {string} environmentName - "dev" or "prod".
   * @param {string} host - IP address or domain.
   * @param {string} repositoryRoot - Absolute path of the repository root.
   * @returns {SslGenerator} A new generator instance.
   */
  constructor(runner, tracker, environmentName, host, repositoryRoot) {
    this.runner = runner;
    this.tracker = tracker;
    this.environmentName = environmentName;
    this.host = host;
    this.repositoryRoot = repositoryRoot;
  }

  /**
   * Creates the certificate and private key with openssl.
   *
   * @returns {Promise<void>} Resolves when the files are written.
   */
  async generate() {
    this.tracker.setTotal(SslGenerator.PHASE_ID, 1);
    this.tracker.detail = this.host;

    const certificateDirectory = this.#prepareCertificateDirectory();

    await this.runner.run("openssl", [
      "req",
      "-x509",
      "-nodes",
      "-newkey",
      "rsa:4096",
      "-keyout",
      path.join(certificateDirectory, "privkey.pem"),
      "-out",
      path.join(certificateDirectory, "fullchain.pem"),
      "-days",
      "3650",
      "-subj",
      `/CN=${this.host}`,
      "-addext",
      `subjectAltName=${this.#buildSubjectAlternativeName()}`,
    ]);

    this.tracker.advance(SslGenerator.PHASE_ID);
  }

  /**
   * Creates the output directory for the certificate.
   *
   * @returns {string} Absolute path of the directory.
   */
  #prepareCertificateDirectory() {
    const safeHostName = this.host.replaceAll(":", "_");
    const certificateDirectory = path.join(
      this.repositoryRoot,
      "generated",
      this.environmentName,
      "build",
      "nginx",
      "ssl",
      "self-signed",
      safeHostName,
    );
    fs.mkdirSync(certificateDirectory, { recursive: true });
    fs.chmodSync(certificateDirectory, 0o755);
    return certificateDirectory;
  }

  /**
   * Builds the subjectAltName value for an IP address or a domain.
   *
   * @returns {string} For example "IP:1.2.3.4" or "DNS:example.com".
   */
  #buildSubjectAlternativeName() {
    const isIpAddress = /^\d{1,3}(\.\d{1,3}){3}$/.test(this.host);
    return isIpAddress ? `IP:${this.host}` : `DNS:${this.host}`;
  }
}