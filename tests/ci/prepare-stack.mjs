/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Prepares the prod stack for the E2E tests without the questions of the installer: generates its configs and
 * certificate with the steps of the installer and writes the address and the password to `tests/.env`.
 * It is meant for GitHub Actions and refuses to replace an existing `tests/.env`.
 */

import fs from "node:fs";
import path from "node:path";
import process from "node:process";

import { CommandRunner } from "../../build/scripts/installer/src/process/CommandRunner.mjs";
import { ProgressTracker } from "../../build/scripts/installer/src/progress/ProgressTracker.mjs";
import { ConfigGenerator } from "../../build/scripts/installer/src/steps/ConfigGenerator.mjs";
import { SslGenerator } from "../../build/scripts/installer/src/steps/SslGenerator.mjs";

const ENVIRONMENT_NAME = "prod";
const HOST = "127.0.0.1";

const repositoryRoot = path.resolve(import.meta.dirname, "..", "..");
const testsEnvironmentPath = path.join(repositoryRoot, "tests", ".env");

if (fs.existsSync(testsEnvironmentPath)) {
  console.error(`Error: ${testsEnvironmentPath} already exists.`);
  process.exit(1);
}

const tracker = new ProgressTracker([
  { id: ConfigGenerator.PHASE_ID, label: "Generating configs", weight: 1 },
  { id: SslGenerator.PHASE_ID, label: "Generating SSL certificate", weight: 1 },
]);

const { adminPassword } = await new ConfigGenerator(
  tracker,
  ENVIRONMENT_NAME,
  HOST,
  false,
  repositoryRoot,
).generate();

await new SslGenerator(
  new CommandRunner(process.stderr),
  tracker,
  ENVIRONMENT_NAME,
  HOST,
  repositoryRoot,
).generate();

// Hides the password in the log of the workflow.
if (process.env.GITHUB_ACTIONS) console.log(`::add-mask::${adminPassword}`);

fs.writeFileSync(
  testsEnvironmentPath,
  [
    `COBALT_URL=https://${HOST}`,
    "COBALT_BASE=",
    "COBALT_LOGIN=admin",
    `COBALT_PASSWORD=${adminPassword}`,
    "",
  ].join("\n"),
  { mode: 0o600 },
);
