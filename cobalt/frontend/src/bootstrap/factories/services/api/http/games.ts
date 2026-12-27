/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { HttpGamesApiService } from "@/services"
import type { IHttpClient, IHttpGamesApiService } from "@/contracts"

/**
 * Creates the {@link HttpGamesApiService} of the application. Called once by {@link setupProviders}.
 *
 * @param client - HTTP client that sends the requests.
 * @returns The new instance.
 */
export function createHttpGamesApiService(client: IHttpClient): IHttpGamesApiService {
  return new HttpGamesApiService(client)
}