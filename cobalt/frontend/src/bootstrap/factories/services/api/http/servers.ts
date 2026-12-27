/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { HttpServersApiService } from "@/services"
import type { IHttpClient, IHttpServersApiService } from "@/contracts"

/**
 * Creates the {@link HttpServersApiService} of the application. Called once by {@link setupProviders}.
 *
 * @param client - HTTP client that sends the requests.
 * @returns The new instance.
 */
export function createHttpServersApiService(client: IHttpClient): IHttpServersApiService {
  return new HttpServersApiService(client)
}