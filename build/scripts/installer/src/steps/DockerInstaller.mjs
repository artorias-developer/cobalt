/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { spawnSync } from "node:child_process";
import fs from "node:fs";

/**
 * Detects and installs Docker and the Docker Compose plugin.
 */
export class DockerInstaller {
  static PHASE_ID = "docker";
  static DOCKER_REPOSITORY_URL = "https://download.docker.com/linux";

  /**
   * Creates an installer.
   *
   * @param {CommandRunner} runner - Command runner.
   * @param {ProgressTracker} tracker - Progress tracker.
   * @param {object} status - Result of {@link DockerInstaller.detect}.
   * @returns {DockerInstaller} A new installer instance.
   */
  constructor(runner, tracker, status) {
    this.runner = runner;
    this.tracker = tracker;
    this.status = status;
  }

  /**
   * Checks whether Docker and Docker Compose are installed.
   *
   * @returns {object} An object with hasDocker (boolean) and hasCompose (boolean).
   */
  static detect() {
    const hasDocker = !spawnSync("docker", ["--version"], { stdio: "ignore" }).error;
    const hasCompose =
      hasDocker && spawnSync("docker", ["compose", "version"], { stdio: "ignore" }).status === 0;
    return { hasDocker, hasCompose };
  }

  /**
   * Installs whatever is missing, reporting progress per executed command.
   *
   * @returns {Promise<void>} Resolves when Docker and Compose are available.
   */
  async install() {
    if (this.status.hasCompose) {
      this.tracker.setTotal(DockerInstaller.PHASE_ID, 1);
      this.tracker.finish(DockerInstaller.PHASE_ID);
      return;
    }

    const commandPlan = this.status.hasDocker ? this.#buildComposePluginPlan() : this.#buildFullInstallPlan();
    this.tracker.setTotal(DockerInstaller.PHASE_ID, commandPlan.length);

    for (const step of commandPlan) {
      this.tracker.detail = [step.command, ...step.commandArguments].join(" ").slice(0, 60);
      await this.runner.run(step.command, step.commandArguments, {
        elevated: true,
        standardInput: step.standardInput,
      });
      this.tracker.advance(DockerInstaller.PHASE_ID);
    }
  }

  /**
   * Plan for installing only the Compose plugin.
   *
   * @returns {object[]} Steps with command, commandArguments and optional standardInput.
   */
  #buildComposePluginPlan() {
    return [
      { command: "apt-get", commandArguments: ["update"] },
      { command: "apt-get", commandArguments: ["install", "-y", "docker-compose-plugin"] },
    ];
  }

  /**
   * Plan for installing Docker Engine and all plugins from the official repository.
   *
   * @returns {object[]} Steps with command, commandArguments and optional standardInput.
   */
  #buildFullInstallPlan() {
    const repository = this.#resolveRepository();
    const repositoryUrl = `${DockerInstaller.DOCKER_REPOSITORY_URL}/${repository.distribution}`;

    return [
      { command: "apt-get", commandArguments: ["update"] },
      { command: "apt-get", commandArguments: ["install", "-y", "ca-certificates", "curl"] },
      { command: "install", commandArguments: ["-m", "0755", "-d", "/etc/apt/keyrings"] },
      {
        command: "curl",
        commandArguments: ["-fsSL", `${repositoryUrl}/gpg`, "-o", "/etc/apt/keyrings/docker.asc"],
      },
      { command: "chmod", commandArguments: ["a+r", "/etc/apt/keyrings/docker.asc"] },
      {
        command: "tee",
        commandArguments: ["/etc/apt/sources.list.d/docker.sources"],
        standardInput: this.#buildSourcesFile(repositoryUrl, repository.codename),
      },
      { command: "apt-get", commandArguments: ["update"] },
      {
        command: "apt-get",
        commandArguments: [
          "install",
          "-y",
          "docker-ce",
          "docker-ce-cli",
          "containerd.io",
          "docker-buildx-plugin",
          "docker-compose-plugin",
        ],
      },
    ];
  }

  /**
   * Builds the contents of the Docker apt sources file.
   *
   * @param {string} repositoryUrl - Docker repository URL for the detected distribution.
   * @param {string} codename - Release codename (for example "bookworm" or "jammy").
   * @returns {string} The sources file text.
   */
  #buildSourcesFile(repositoryUrl, codename) {
    const architecture = spawnSync("dpkg", ["--print-architecture"], { encoding: "utf8" }).stdout.trim();
    return [
      "Types: deb",
      `URIs: ${repositoryUrl}`,
      `Suites: ${codename}`,
      "Components: stable",
      `Architectures: ${architecture}`,
      "Signed-By: /etc/apt/keyrings/docker.asc",
      "",
    ].join("\n");
  }

  /**
   * Picks the Docker repository (ubuntu or debian) and release codename from /etc/os-release.
   *
   * Ubuntu derivatives (for example Linux Mint) expose UBUNTU_CODENAME and use the
   * Ubuntu repository. Everything else (Debian, Raspberry Pi OS, ...) uses the Debian one.
   *
   * @returns {object} An object with distribution ("ubuntu" or "debian") and codename (string).
   */
  #resolveRepository() {
    const releaseText = fs.readFileSync("/etc/os-release", "utf8");
    const readValue = (key) => releaseText.match(new RegExp(`^${key}=("?)(.*)\\1$`, "m"))?.[2];

    const ubuntuCodename = readValue("UBUNTU_CODENAME");
    if (ubuntuCodename) return { distribution: "ubuntu", codename: ubuntuCodename };

    const versionCodename = readValue("VERSION_CODENAME");
    if (versionCodename) return { distribution: "debian", codename: versionCodename };

    throw new Error("Could not detect the release codename from /etc/os-release");
  }
}