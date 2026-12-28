/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { MetricEntity, WsMessageEntity, WsServerMessageEntity } from "@/types"

/**
 * Live load values for the charts. The history comes from {@link IHttpMetricsApiService}. Every subscribe needs an
 * unsubscribe with the same handler, usually in `onUnmounted`. Implemented by {@link WsMetricsApiService}.
 */
export interface IWsMetricsApiService {
  /**
   * Starts receiving the CPU load of the host.
   *
   * @param handler - Called with every new value.
   * @param reconnectHandler - Called after a lost connection is restored. The data sent meanwhile does not come again,
   *   so the history has to be loaded here.
   */
  subscribeHostCpu(handler: (metric: WsMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void

  /**
   * Stops what {@link IWsMetricsApiService.subscribeHostCpu} started.
   *
   * @param handler - The same function that was passed on subscribe.
   * @param reconnectHandler - The same function that was passed on subscribe.
   */
  unsubscribeHostCpu(handler: (metric: WsMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void

  /**
   * Starts receiving the memory usage of the host.
   *
   * @param handler - Called with every new value.
   * @param reconnectHandler - Called after a lost connection is restored. The data sent meanwhile does not come again,
   *   so the history has to be loaded here.
   */
  subscribeHostRam(handler: (metric: WsMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void

  /**
   * Stops what {@link IWsMetricsApiService.subscribeHostRam} started.
   *
   * @param handler - The same function that was passed on subscribe.
   * @param reconnectHandler - The same function that was passed on subscribe.
   */
  unsubscribeHostRam(handler: (metric: WsMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void

  /**
   * Starts receiving the CPU load of a game server.
   *
   * @param serverId - Server ID.
   * @param handler - Called with every new value. It gets the values of all subscribed servers, check `server_id`.
   * @param reconnectHandler - Called after a lost connection is restored. The data sent meanwhile does not come again,
   *   so the history has to be loaded here.
   */
  subscribeServerCpu(serverId: number, handler: (metric: WsServerMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void

  /**
   * Stops what {@link IWsMetricsApiService.subscribeServerCpu} started.
   *
   * @param serverId - Server ID.
   * @param handler - The same function that was passed on subscribe.
   * @param reconnectHandler - The same function that was passed on subscribe.
   */
  unsubscribeServerCpu(serverId: number, handler: (metric: WsServerMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void

  /**
   * Starts receiving the memory usage of a game server.
   *
   * @param serverId - Server ID.
   * @param handler - Called with every new value. It gets the values of all subscribed servers, check `server_id`.
   * @param reconnectHandler - Called after a lost connection is restored. The data sent meanwhile does not come again,
   *   so the history has to be loaded here.
   */
  subscribeServerRam(serverId: number, handler: (metric: WsServerMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void

  /**
   * Stops what {@link IWsMetricsApiService.subscribeServerRam} started.
   *
   * @param serverId - Server ID.
   * @param handler - The same function that was passed on subscribe.
   * @param reconnectHandler - The same function that was passed on subscribe.
   */
  unsubscribeServerRam(serverId: number, handler: (metric: WsServerMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void
}