/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { HttpUsersApiService } from "@/services"
import type { IHttpClient, IHttpUsersApiService } from "@/contracts"

/**
 * Creates the {@link HttpUsersApiService} of the application. Called once by {@link setupProviders}.
 *
 * @param client - HTTP client that sends the requests.
 * @returns The new instance.
 */
export function createHttpUsersApiService(client: IHttpClient): IHttpUsersApiService {
  return new HttpUsersApiService(client)
}