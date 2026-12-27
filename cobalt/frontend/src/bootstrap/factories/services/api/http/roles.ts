/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { HttpRolesApiService } from "@/services"
import type { IHttpClient, IHttpRolesApiService } from "@/contracts"

/**
 * Creates the {@link HttpRolesApiService} of the application. Called once by {@link setupProviders}.
 *
 * @param client - HTTP client that sends the requests.
 * @returns The new instance.
 */
export function createHttpRolesApiService(client: IHttpClient): IHttpRolesApiService {
  return new HttpRolesApiService(client)
}