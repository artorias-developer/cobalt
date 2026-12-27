/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

import { BuildStepCounter } from "../progress/BuildStepCounter.mjs";

/**
 * Pulls, builds and starts the Docker Compose services. The progress follows the output of the commands,
 * see {@link BuildStepCounter}.
 */
export class ComposeDeployer {
  static PULL_PHASE_ID = "pull";
  static BUILD_PHASE_ID = "build";
  static START_PHASE_ID = "up";
  static PULLED_PATTERN = /\bPulled\b/;
  static STARTED_PATTERN = /Container\s+(\S+)\s+(?:Started|Running|Healthy)\b/;
  static DEFAULT_VERSION = "latest";
  static VERSION_FILE_NAME = "VERSION";

  /**
   * Creates a deployer.
   *
   * @param {CommandRunner} runner - Command runner.
   * @param {ProgressTracker} tracker - Progress tracker.
   * @param {string} environmentName - "dev" or "prod".
   * @param {string} port - HTTPS port passed to Compose as HTTPS_PORT.
   * @param {string} composeRoot - Directory that contains the <environment>/docker-compose.yml files.
   * @param {string} repositoryRoot - Repository root, used to detect the release version.
   * @returns {ComposeDeployer} A new deployer instance.
   */
  constructor(runner, tracker, environmentName, port, composeRoot, repositoryRoot) {
    this.runner = runner;
    this.tracker = tracker;
    this.port = port;
    this.version = ComposeDeployer.detectVersion(repositoryRoot);
    this.composeFile = path.join(composeRoot, environmentName, "docker-compose.yml");
    this.baseArguments = ["compose", "--progress", "plain", "--all-resources", "-f", this.composeFile];
  }

  /**
   * Detects the release version of the checked-out sources.
   *
   * Order: exact git tag, then the VERSION file, then "latest".
   *
   * @param {string} repositoryRoot - Repository root.
   * @returns {string} Version used as the image tag.
   */
  static detectVersion(repositoryRoot) {
    const gitResult = spawnSync("git", ["describe", "--tags", "--exact-match"], {
      cwd: repositoryRoot,
      encoding: "utf8",
    });

    if (gitResult.status === 0 && gitResult.stdout.trim()) return gitResult.stdout.trim();

    try {
      const versionFile = path.join(repositoryRoot, ComposeDeployer.VERSION_FILE_NAME);
      const fileVersion = fs.readFileSync(versionFile, "utf8").trim();
      if (fileVersion) return fileVersion;
    } catch {
      // No VERSION file: fall through to the default.
    }

    return ComposeDeployer.DEFAULT_VERSION;
  }

  /**
   * Runs the whole deployment: pull, build, start.
   *
   * @returns {Promise<void>} Resolves when all containers are started.
   */
  async deploy() {
    if (!fs.existsSync(this.composeFile)) throw new Error(`File not found: ${this.composeFile}`);

    const services = await this.#readServices();

    if (!services) {
      await this.#deployCombined();
      return;
    }

    await this.#pullImages(services.filter((service) => service.hasImage && !service.hasBuild));
    await this.#buildImages(services.filter((service) => service.hasBuild));
    await this.#startContainers(services);
  }

  /**
   * Runs a docker compose subcommand with the shared arguments and environment.
   *
   * @param {string[]} subcommandArguments - Subcommand and its arguments.
   * @param {object} options - Options forwarded to {@link CommandRunner.run}.
   * @returns {Promise<string>} Captured output when requested.
   */
  #runCompose(subcommandArguments, options = {}) {
    return this.runner.run("docker", [...this.baseArguments, ...subcommandArguments], {
      ...options,
      environment: {
        HTTPS_PORT: this.port,
        COBALT_VERSION: this.version,
        ...options.environment,
      },
    });
  }

  /**
   * Reads the service list from the resolved Compose configuration.
   *
   * The configuration contains every value of the .env files, so its output is hidden from the log.
   *
   * @returns {Promise<object[]|null>} Services with name, hasBuild and hasImage, or null when unavailable.
   */
  async #readServices() {
    try {
      const configurationJson = await this.#runCompose(["config", "--format", "json"], {
        captureOutput: true,
        hideOutput: true,
      });
      const configuration = JSON.parse(configurationJson);
      const services = Object.entries(configuration.services ?? {}).map(([name, definition]) => ({
        name,
        hasBuild: Boolean(definition.build),
        hasImage: Boolean(definition.image),
      }));
      return services.length > 0 ? services : null;
    } catch {
      return null;
    }
  }

  /**
   * Fallback used when the service list cannot be read: one combined command.
   *
   * @returns {Promise<void>} Resolves when the command exits.
   */
  async #deployCombined() {
    this.tracker.start(ComposeDeployer.START_PHASE_ID, "Building and starting containers");
    this.tracker.setTotal(ComposeDeployer.START_PHASE_ID, 1);
    await this.#runCompose(["up", "-d", "--build"]);
    this.tracker.finish(ComposeDeployer.PULL_PHASE_ID);
    this.tracker.finish(ComposeDeployer.BUILD_PHASE_ID);
    this.tracker.finish(ComposeDeployer.START_PHASE_ID);
  }

  /**
   * Pulls prebuilt images, advancing once per pulled image.
   *
   * @param {object[]} services - Services whose images must be pulled.
   * @returns {Promise<void>} Resolves when all images are pulled.
   */
  async #pullImages(services) {
    this.tracker.start(ComposeDeployer.PULL_PHASE_ID);

    if (services.length === 0) {
      this.tracker.finish(ComposeDeployer.PULL_PHASE_ID);
      return;
    }

    this.tracker.setTotal(ComposeDeployer.PULL_PHASE_ID, services.length);

    await this.#runCompose(["pull", ...services.map((service) => service.name)], {
      onLine: (line) => {
        if (!ComposeDeployer.PULLED_PATTERN.test(line)) return;
        this.tracker.detail = line.replace(/^[^\w]+/, "").slice(0, 50);
        this.tracker.advance(ComposeDeployer.PULL_PHASE_ID);
      },
    });

    this.tracker.finish(ComposeDeployer.PULL_PHASE_ID);
  }

  /**
   * Builds images one service at a time.
   *
   * @param {object[]} services - Services that must be built.
   * @returns {Promise<void>} Resolves when all images are built.
   */
  async #buildImages(services) {
    this.tracker.start(ComposeDeployer.BUILD_PHASE_ID);

    if (services.length === 0) {
      this.tracker.finish(ComposeDeployer.BUILD_PHASE_ID);
      return;
    }

    this.tracker.setTotal(ComposeDeployer.BUILD_PHASE_ID, services.length);

    for (let serviceIndex = 0; serviceIndex < services.length; serviceIndex++) {
      await this.#buildService(services[serviceIndex].name, serviceIndex);
    }

    this.tracker.finish(ComposeDeployer.BUILD_PHASE_ID);
  }

  /**
   * Builds a single service, advancing with each completed BuildKit step.
   *
   * @param {string} serviceName - Service to build.
   * @param {number} serviceIndex - Zero-based position of the service in the build list.
   * @returns {Promise<void>} Resolves when the service image is built.
   */
  async #buildService(serviceName, serviceIndex) {
    const stepCounter = new BuildStepCounter();
    this.tracker.detail = serviceName;

    await this.#runCompose(["build", serviceName], {
      onLine: (line) => {
        if (!stepCounter.handleLine(line)) return;
        this.tracker.detail = `${serviceName} ${stepCounter.completedSteps}/${stepCounter.totalSteps}`;
        this.tracker.setDone(ComposeDeployer.BUILD_PHASE_ID, serviceIndex + stepCounter.fraction);
      },
    });

    this.tracker.setDone(ComposeDeployer.BUILD_PHASE_ID, serviceIndex + 1);
  }

  /**
   * Starts containers, advancing once per started container.
   *
   * @param {object[]} services - All services of the project.
   * @returns {Promise<void>} Resolves when the containers are started.
   */
  async #startContainers(services) {
    this.tracker.start(ComposeDeployer.START_PHASE_ID);
    this.tracker.setTotal(ComposeDeployer.START_PHASE_ID, services.length);

    const startedContainers = new Set();

    await this.#runCompose(["up", "-d", "--no-build"], {
      onLine: (line) => {
        const match = line.match(ComposeDeployer.STARTED_PATTERN);
        if (!match || startedContainers.has(match[1])) return;
        startedContainers.add(match[1]);
        this.tracker.detail = match[1];
        this.tracker.setDone(ComposeDeployer.START_PHASE_ID, startedContainers.size);
      },
    });

    this.tracker.finish(ComposeDeployer.START_PHASE_ID);
  }
}