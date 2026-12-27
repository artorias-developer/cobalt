/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IHttpClient, IHttpAuthApiService } from "@/contracts"
import type { AuthLoginRequest, AuthChangeCredentialsRequest } from "@/types"

/**
 * Requests of `/api/v1/auth`, see {@link IHttpAuthApiService}.
 */
export class HttpAuthApiService implements IHttpAuthApiService {
  private readonly prefix = "/api/v1/auth"
  private readonly client: IHttpClient

  constructor(client: IHttpClient) {
    this.client = client
  }

  /** {@inheritDoc IHttpAuthApiService.login} */
  async login(data: AuthLoginRequest): Promise<void> {
    return this.client.post<void>(`${this.prefix}/login`, data, {
      skipAuthHandling: true
    })
  }

  /** {@inheritDoc IHttpAuthApiService.logout} */
  async logout(): Promise<void> {
    return this.client.post<void>(`${this.prefix}/logout`)
  }

  /** {@inheritDoc IHttpAuthApiService.updateCredentials} */
  async updateCredentials(data: AuthChangeCredentialsRequest): Promise<void> {
    return this.client.patch<void>(`${this.prefix}/credentials`, data)
  }
}