/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { PassThrough } from "node:stream";
import { afterEach, beforeEach, describe, test } from "node:test";

import { CommandRunner } from "../../build/scripts/installer/src/process/CommandRunner.mjs";
import { ComposeDeployer } from "../../build/scripts/installer/src/steps/ComposeDeployer.mjs";

const SECRET = "test-secret-value";
const ENVIRONMENT_NAME = "dev";

// Stands in for docker: prints a resolved configuration with a secret, like the real "compose config".
const FAKE_DOCKER = `#!/bin/sh
case "$*" in
  *" config "*)
    echo "warning near ${SECRET}" >&2
    echo '{"services":{"backend":{"build":{},"environment":{"APP_PEPPER":"${SECRET}"}}}}'
    ;;
  *) echo "visible output" ;;
esac
`;

describe("ComposeDeployer log output", () => {
  let directory;
  let originalPath;

  beforeEach(() => {
    directory = fs.mkdtempSync(path.join(os.tmpdir(), "cobalt-installer-test-"));
    fs.writeFileSync(path.join(directory, "docker"), FAKE_DOCKER, { mode: 0o755 });
    fs.mkdirSync(path.join(directory, ENVIRONMENT_NAME));
    fs.writeFileSync(path.join(directory, ENVIRONMENT_NAME, "docker-compose.yml"), "services: {}\n");

    originalPath = process.env.PATH;
    process.env.PATH = `${directory}${path.delimiter}${originalPath}`;
  });

  afterEach(() => {
    process.env.PATH = originalPath;
    fs.rmSync(directory, { recursive: true, force: true });
  });

  test("keeps the resolved configuration out of the log and the error tail", async () => {
    const logStream = new PassThrough();
    const runner = new CommandRunner(logStream);
    const startedPhases = [];
    const tracker = new Proxy({}, {
      get: (_, method) => (phaseId) => {
        if (method === "start") startedPhases.push(phaseId);
      },
    });

    await new ComposeDeployer(runner, tracker, ENVIRONMENT_NAME, "443", directory, directory).deploy();

    const log = logStream.read().toString();

    assert.ok(!log.includes(SECRET));
    assert.ok(!runner.outputTail.join("\n").includes(SECRET));
    assert.ok(log.includes(CommandRunner.HIDDEN_OUTPUT_NOTICE));
    // Other commands are still logged, and the hidden configuration is still read.
    assert.ok(log.includes("visible output"));
    assert.ok(startedPhases.includes(ComposeDeployer.BUILD_PHASE_ID));
  });
});
