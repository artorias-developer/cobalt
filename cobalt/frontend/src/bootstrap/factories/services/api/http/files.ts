/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { HttpFilesApiService } from "@/services"
import type { IHttpClient, IHttpFilesApiService } from "@/contracts"

/**
 * Creates the {@link HttpFilesApiService} of the application. Called once by {@link setupProviders}.
 *
 * @param client - HTTP client that sends the requests.
 * @returns The new instance.
 */
export function createHttpFilesApiService(client: IHttpClient): IHttpFilesApiService {
  return new HttpFilesApiService(client)
}