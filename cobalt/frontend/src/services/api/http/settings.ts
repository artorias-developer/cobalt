/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IHttpClient, IHttpSettingsApiService } from "@/contracts"
import type { SettingsEntity, SettingsUpdateRequest } from "@/types"

/**
 * Requests of `/api/v1/settings`, see {@link IHttpSettingsApiService}.
 */
export class HttpSettingsApiService implements IHttpSettingsApiService {
  private readonly prefix = "/api/v1/settings"
  private readonly client: IHttpClient

  constructor(client: IHttpClient) {
    this.client = client
  }

  /** {@inheritDoc IHttpSettingsApiService.updateMe} */
  async updateMe(data: SettingsUpdateRequest): Promise<SettingsEntity> {
    return this.client.patch<SettingsEntity>(`${this.prefix}/me`, data)
  }

  /** {@inheritDoc IHttpSettingsApiService.clearCache} */
  async clearCache(): Promise<void> {
    return this.client.delete<void>(`${this.prefix}/cache`)
  }

  /** {@inheritDoc IHttpSettingsApiService.clearContainers} */
  async clearContainers(): Promise<void> {
    return this.client.delete<void>(`${this.prefix}/containers`)
  }
}