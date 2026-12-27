/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { DiskMetricsEntity, MetricEntity } from "@/types"

/**
 * Load history of the host and of the game servers. New values come through {@link IWsMetricsApiService}.
 * Implemented by {@link HttpMetricsApiService}.
 */
export interface IHttpMetricsApiService {
  /**
   * Gets the disk usage of the host. It is checked on a schedule and kept in the cache.
   *
   * @param refresh - `true` to check the disk now and not use the cached value.
   * @returns Total and free space with the time of the last and the next check.
   */
  getHostDisk(refresh?: boolean): Promise<DiskMetricsEntity>

  /**
   * Gets the latest CPU load of the host.
   *
   * @returns Load in percent and its time.
   */
  getHostLastCpu(): Promise<MetricEntity>

  /**
   * Gets the latest memory usage of the host.
   *
   * @returns Usage in percent and its time.
   */
  getHostLastRam(): Promise<MetricEntity>

  /**
   * Gets the CPU history of the host for the chart.
   *
   * @returns Values from old to new.
   */
  getHostAllCpu(): Promise<MetricEntity[]>

  /**
   * Gets the memory history of the host for the chart.
   *
   * @returns Values from old to new.
   */
  getHostAllRam(): Promise<MetricEntity[]>

  /**
   * Gets the latest CPU load of a game server.
   *
   * @param serverId - Server ID.
   * @returns Load in percent and its time.
   */
  getServerLastCpu(serverId: number): Promise<MetricEntity>

  /**
   * Gets the latest memory usage of a game server.
   *
   * @param serverId - Server ID.
   * @returns Usage in percent and its time.
   */
  getServerLastRam(serverId: number): Promise<MetricEntity>

  /**
   * Gets the CPU history of a game server for the chart.
   *
   * @param serverId - Server ID.
   * @returns Values from old to new.
   */
  getServerAllCpu(serverId: number): Promise<MetricEntity[]>

  /**
   * Gets the memory history of a game server for the chart.
   *
   * @param serverId - Server ID.
   * @returns Values from old to new.
   */
  getServerAllRam(serverId: number): Promise<MetricEntity[]>
}