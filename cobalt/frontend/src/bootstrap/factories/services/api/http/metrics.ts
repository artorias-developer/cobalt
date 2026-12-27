/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { HttpMetricsApiService } from "@/services"
import type { IHttpClient, IHttpMetricsApiService } from "@/contracts"

/**
 * Creates the {@link HttpMetricsApiService} of the application. Called once by {@link setupProviders}.
 *
 * @param client - HTTP client that sends the requests.
 * @returns The new instance.
 */
export function createHttpMetricsApiService(client: IHttpClient): IHttpMetricsApiService {
  return new HttpMetricsApiService(client)
}