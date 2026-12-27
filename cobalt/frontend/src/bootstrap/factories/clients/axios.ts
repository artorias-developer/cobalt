/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { Router } from "vue-router"

import { HttpAxiosClient } from "@/clients"

/**
 * Creates the {@link HttpAxiosClient} of the application. Called once by {@link setupProviders}.
 *
 * @param router - Router that opens the login page after 401.
 * @param t - Translation function for the notifications.
 * @returns The new instance.
 */
export function createHttpAxiosClient(router: Router, t: (key: string) => string): HttpAxiosClient {
  return new HttpAxiosClient(router, t)
}