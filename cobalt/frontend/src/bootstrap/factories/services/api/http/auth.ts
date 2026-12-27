/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { HttpAuthApiService } from "@/services"
import type { IHttpClient, IHttpAuthApiService } from "@/contracts"

/**
 * Creates the {@link HttpAuthApiService} of the application. Called once by {@link setupProviders}.
 *
 * @param client - HTTP client that sends the requests.
 * @returns The new instance.
 */
export function createHttpAuthApiService(client: IHttpClient): IHttpAuthApiService {
  return new HttpAuthApiService(client)
}