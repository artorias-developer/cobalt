/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IHttpClient, IHttpLogsApiService } from "@/contracts"
import type { LogEntity } from "@/types"

/**
 * Requests of `/api/v1/logs`, see {@link IHttpLogsApiService}.
 */
export class HttpLogsApiService implements IHttpLogsApiService {
  private readonly prefix = "/api/v1/logs"
  private readonly client: IHttpClient

  constructor(client: IHttpClient) {
    this.client = client
  }

  /** {@inheritDoc IHttpLogsApiService.getHostAll} */
  async getHostAll(): Promise<LogEntity[]> {
    return this.client.get<LogEntity[]>(`${this.prefix}/host`)
  }

  /** {@inheritDoc IHttpLogsApiService.getServerAll} */
  async getServerAll(serverId: number): Promise<LogEntity[]> {
    return this.client.get<LogEntity[]>(`${this.prefix}/servers/${serverId}`)
  }
}