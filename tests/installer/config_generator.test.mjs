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
import { afterEach, beforeEach, describe, test } from "node:test";
import { parseEnv } from "node:util";

import { ConfigGenerator } from "../../build/scripts/installer/src/steps/ConfigGenerator.mjs";

const PROJECT_ROOT = path.resolve(import.meta.dirname, "..", "..");
const SECRET_NAMES = ["APP_PEPPER", "APP_ADMIN_PASSWORD", "POSTGRES_PASSWORD", "REDIS_PASSWORD"];

for (const environmentName of ["dev", "prod"]) {
  describe(`ConfigGenerator (${environmentName})`, () => {
    let root;

    const generate = (host = "127.0.0.1", useBasePath = true) => {
      const tracker = { setTotal() {}, advance() {} };
      return new ConfigGenerator(tracker, environmentName, host, useBasePath, root).generate();
    };
    const environmentPath = (service) => path.join(root, "generated", environmentName, "build", service, ".env");
    const readEnvironment = (service) => parseEnv(fs.readFileSync(environmentPath(service), "utf8"));

    beforeEach(() => {
      root = fs.mkdtempSync(path.join(os.tmpdir(), "cobalt-installer-test-"));
      fs.mkdirSync(path.join(root, "cobalt", "backend"), { recursive: true });

      const templates = ["backend", "postgres", "redis", "nginx", "frontend"].map(
        (service) => path.join("build", environmentName, service, ".env.example"),
      );
      templates.push(path.join("build", "shared", "backend", "alembic.ini.example"));

      for (const template of templates) {
        fs.mkdirSync(path.dirname(path.join(root, template)), { recursive: true });
        fs.copyFileSync(path.join(PROJECT_ROOT, template), path.join(root, template));
      }
    });

    afterEach(() => fs.rmSync(root, { recursive: true, force: true }));

    test("generates random secrets for a new installation", async () => {
      const result = await generate();
      const backend = readEnvironment("backend");

      for (const name of SECRET_NAMES) assert.match(backend[name], /^[0-9a-f]{24,64}$/);
      assert.equal(new Set(SECRET_NAMES.map((name) => backend[name])).size, SECRET_NAMES.length);
      assert.equal(result.adminPassword, backend.APP_ADMIN_PASSWORD);
      assert.equal(result.isExistingInstallation, false);
    });

    test("keeps secrets and base path when it runs again, but applies new answers", async () => {
      const first = await generate();
      const before = readEnvironment("backend");
      const second = await generate("example.com");
      const after = readEnvironment("backend");

      for (const name of SECRET_NAMES) assert.equal(after[name], before[name]);
      assert.equal(readEnvironment("postgres").POSTGRES_PASSWORD, before.POSTGRES_PASSWORD);
      assert.equal(readEnvironment("redis").REDIS_PASSWORD, before.REDIS_PASSWORD);
      assert.equal(second.appBasePath, first.appBasePath);
      assert.equal(readEnvironment("nginx").APP_BASE_URL, first.appBasePath);
      assert.equal(after.APP_DOMAIN, "example.com");
      assert.equal(second.isExistingInstallation, true);
    });

    test("removes the base path when it is declined", async () => {
      await generate();

      assert.equal((await generate("127.0.0.1", false)).appBasePath, "");
      assert.equal(readEnvironment("nginx").APP_BASE_URL, "");
    });

    test("does not report an admin password for an installation older than it", async () => {
      await generate();
      const contents = fs.readFileSync(environmentPath("backend"), "utf8");
      fs.writeFileSync(environmentPath("backend"), contents.replace(/^APP_ADMIN_PASSWORD=.*\n/m, ""));

      assert.equal((await generate()).adminPassword, null);
      assert.match(readEnvironment("backend").APP_ADMIN_PASSWORD, /^[0-9a-f]{24}$/);
    });
  });
}
