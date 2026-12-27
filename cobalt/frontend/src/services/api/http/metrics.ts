/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IHttpClient, IHttpMetricsApiService } from "@/contracts"
import type { DiskMetricsEntity, MetricEntity } from "@/types"

/**
 * Requests of `/api/v1/metrics`, see {@link IHttpMetricsApiService}.
 */
export class HttpMetricsApiService implements IHttpMetricsApiService {
  private readonly prefix = "/api/v1/metrics"
  private readonly client: IHttpClient

  constructor(client: IHttpClient) {
    this.client = client
  }

  /** {@inheritDoc IHttpMetricsApiService.getHostDisk} */
  async getHostDisk(refresh: boolean = false): Promise<DiskMetricsEntity> {
    return this.client.get<DiskMetricsEntity>(`${this.prefix}/host/disk`, {
      params: { refresh }
    })
  }

  /** {@inheritDoc IHttpMetricsApiService.getHostLastCpu} */
  async getHostLastCpu(): Promise<MetricEntity> {
    return this.client.get<MetricEntity>(`${this.prefix}/host/cpu/last`)
  }

  /** {@inheritDoc IHttpMetricsApiService.getHostLastRam} */
  async getHostLastRam(): Promise<MetricEntity> {
    return this.client.get<MetricEntity>(`${this.prefix}/host/ram/last`)
  }

  /** {@inheritDoc IHttpMetricsApiService.getHostAllCpu} */
  async getHostAllCpu(): Promise<MetricEntity[]> {
    return this.client.get<MetricEntity[]>(`${this.prefix}/host/cpu/all`)
  }

  /** {@inheritDoc IHttpMetricsApiService.getHostAllRam} */
  async getHostAllRam(): Promise<MetricEntity[]> {
    return this.client.get<MetricEntity[]>(`${this.prefix}/host/ram/all`)
  }

  /** {@inheritDoc IHttpMetricsApiService.getServerLastCpu} */
  async getServerLastCpu(serverId: number): Promise<MetricEntity> {
    return this.client.get<MetricEntity>(`${this.prefix}/servers/${serverId}/cpu/last`)
  }

  /** {@inheritDoc IHttpMetricsApiService.getServerLastRam} */
  async getServerLastRam(serverId: number): Promise<MetricEntity> {
    return this.client.get<MetricEntity>(`${this.prefix}/servers/${serverId}/ram/last`)
  }

  /** {@inheritDoc IHttpMetricsApiService.getServerAllCpu} */
  async getServerAllCpu(serverId: number): Promise<MetricEntity[]> {
    return this.client.get<MetricEntity[]>(`${this.prefix}/servers/${serverId}/cpu/all`)
  }

  /** {@inheritDoc IHttpMetricsApiService.getServerAllRam} */
  async getServerAllRam(serverId: number): Promise<MetricEntity[]> {
    return this.client.get<MetricEntity[]>(`${this.prefix}/servers/${serverId}/ram/all`)
  }
}