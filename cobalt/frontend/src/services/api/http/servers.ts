/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IHttpClient, IHttpServersApiService } from "@/contracts"
import type {
  ServerEntity,
  ServersPageEntity,
  ServerStatusEntity,
  ServersPageRequest,
  ServerCreateRequest,
  ServerUpdateRequest,
  ServerUpgradeRequest,
  ServerExecuteRequest
} from "@/types"

/**
 * Requests of `/api/v1/servers`, see {@link IHttpServersApiService}.
 */
export class HttpServersApiService implements IHttpServersApiService {
  private readonly prefix = "/api/v1/servers"
  private readonly client: IHttpClient

  constructor(client: IHttpClient) {
    this.client = client
  }

  /** {@inheritDoc IHttpServersApiService.getPage} */
  async getPage(params: ServersPageRequest): Promise<ServersPageEntity> {
    return this.client.get<ServersPageEntity>(`${this.prefix}/`, { params })
  }

  /** {@inheritDoc IHttpServersApiService.getOne} */
  async getOne(serverId: number): Promise<ServerEntity> {
    return this.client.get<ServerEntity>(`${this.prefix}/${serverId}`)
  }

  /** {@inheritDoc IHttpServersApiService.createOne} */
  async createOne(data: ServerCreateRequest): Promise<ServerEntity> {
    return this.client.post<ServerEntity>(`${this.prefix}/`, data)
  }

  /** {@inheritDoc IHttpServersApiService.updateOne} */
  async updateOne(serverId: number, data: ServerUpdateRequest): Promise<ServerEntity> {
    return this.client.patch<ServerEntity>(`${this.prefix}/${serverId}`, data)
  }

  /** {@inheritDoc IHttpServersApiService.upgradeOne} */
  async upgradeOne(serverId: number, data: ServerUpgradeRequest): Promise<void> {
    return this.client.patch<void>(`${this.prefix}/${serverId}/upgrade`, data)
  }

  /** {@inheritDoc IHttpServersApiService.deleteOne} */
  async deleteOne(serverId: number): Promise<void> {
    return this.client.delete<void>(`${this.prefix}/${serverId}`)
  }

  /** {@inheritDoc IHttpServersApiService.deleteMany} */
  async deleteMany(ids: number[]): Promise<void> {
    return this.client.delete<void>(`${this.prefix}/batch`, { data: ids })
  }

  /** {@inheritDoc IHttpServersApiService.cancelOne} */
  cancelOne(serverId: number): Promise<void> {
    return this.client.post<void>(`${this.prefix}/${serverId}/cancel`)
  }

  /** {@inheritDoc IHttpServersApiService.start} */
  async start(serverId: number): Promise<void> {
    return this.client.post<void>(`${this.prefix}/${serverId}/start`)
  }

  /** {@inheritDoc IHttpServersApiService.stop} */
  async stop(serverId: number): Promise<void> {
    return this.client.post<void>(`${this.prefix}/${serverId}/stop`)
  }

  /** {@inheritDoc IHttpServersApiService.restart} */
  async restart(serverId: number): Promise<void> {
    return this.client.post<void>(`${this.prefix}/${serverId}/restart`)
  }

  /** {@inheritDoc IHttpServersApiService.execute} */
  async execute(serverId: number, data: ServerExecuteRequest): Promise<void> {
    return this.client.post<void>(`${this.prefix}/${serverId}/execute`, data)
  }

  /** {@inheritDoc IHttpServersApiService.status} */
  async status(serverId: number): Promise<ServerStatusEntity> {
    return this.client.get<ServerStatusEntity>(`${this.prefix}/${serverId}/status`)
  }
}