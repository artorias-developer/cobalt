/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { HttpLogsApiService } from "@/services"
import type { IHttpClient, IHttpLogsApiService } from "@/contracts"

/**
 * Creates the {@link HttpLogsApiService} of the application. Called once by {@link setupProviders}.
 *
 * @param client - HTTP client that sends the requests.
 * @returns The new instance.
 */
export function createHttpLogsApiService(client: IHttpClient): IHttpLogsApiService {
  return new HttpLogsApiService(client)
}