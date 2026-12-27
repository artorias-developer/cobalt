/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { HttpSettingsApiService } from "@/services"
import type { IHttpClient, IHttpSettingsApiService } from "@/contracts"

/**
 * Creates the {@link HttpSettingsApiService} of the application. Called once by {@link setupProviders}.
 *
 * @param client - HTTP client that sends the requests.
 * @returns The new instance.
 */
export function createHttpSettingsApiService(client: IHttpClient): IHttpSettingsApiService {
  return new HttpSettingsApiService(client)
}