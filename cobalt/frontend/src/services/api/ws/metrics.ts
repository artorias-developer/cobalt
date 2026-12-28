/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IWsClient, IWsMetricsApiService } from "@/contracts"
import { MetricEventEnum } from "@/types"
import type { MetricEntity, WsMessageEntity, WsServerMessageEntity } from "@/types"

/**
 * Metric events over the shared {@link IWsClient}, see {@link IWsMetricsApiService}.
 */
export class WsMetricsApiService implements IWsMetricsApiService {
  private readonly client: IWsClient

  constructor(client: IWsClient) {
    this.client = client
  }

  /** {@inheritDoc IWsMetricsApiService.subscribeHostCpu} */
  subscribeHostCpu(handler: (message: WsMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void {
    this.client.listenReconnect(reconnectHandler)
    this.client.listen(MetricEventEnum.HOST_CPU_METRIC, handler)
    this.client.subscribe(MetricEventEnum.SUBSCRIBE_HOST_CPU)
  }

  /** {@inheritDoc IWsMetricsApiService.unsubscribeHostCpu} */
  unsubscribeHostCpu(handler: (message: WsMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void {
    this.client.unlistenReconnect(reconnectHandler)
    this.client.unlisten(MetricEventEnum.HOST_CPU_METRIC, handler)
    this.client.unsubscribe(MetricEventEnum.SUBSCRIBE_HOST_CPU, MetricEventEnum.UNSUBSCRIBE_HOST_CPU)
  }

  /** {@inheritDoc IWsMetricsApiService.subscribeHostRam} */
  subscribeHostRam(handler: (message: WsMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void {
    this.client.listenReconnect(reconnectHandler)
    this.client.listen(MetricEventEnum.HOST_RAM_METRIC, handler)
    this.client.subscribe(MetricEventEnum.SUBSCRIBE_HOST_RAM)
  }

  /** {@inheritDoc IWsMetricsApiService.unsubscribeHostRam} */
  unsubscribeHostRam(handler: (message: WsMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void {
    this.client.unlistenReconnect(reconnectHandler)
    this.client.unlisten(MetricEventEnum.HOST_RAM_METRIC, handler)
    this.client.unsubscribe(MetricEventEnum.SUBSCRIBE_HOST_RAM, MetricEventEnum.UNSUBSCRIBE_HOST_RAM)
  }

  /** {@inheritDoc IWsMetricsApiService.subscribeServerCpu} */
  subscribeServerCpu(serverId: number, handler: (message: WsServerMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void {
    this.client.listenReconnect(reconnectHandler)
    this.client.listen(MetricEventEnum.SERVER_CPU_METRIC, handler)
    this.client.subscribe(MetricEventEnum.SUBSCRIBE_SERVER_CPU, {
      server_id: serverId
    })
  }

  /** {@inheritDoc IWsMetricsApiService.unsubscribeServerCpu} */
  unsubscribeServerCpu(serverId: number, handler: (message: WsServerMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void {
    this.client.unlistenReconnect(reconnectHandler)
    this.client.unlisten(MetricEventEnum.SERVER_CPU_METRIC, handler)
    this.client.unsubscribe(MetricEventEnum.SUBSCRIBE_SERVER_CPU, MetricEventEnum.UNSUBSCRIBE_SERVER_CPU, {
      server_id: serverId
    })
  }

  /** {@inheritDoc IWsMetricsApiService.subscribeServerRam} */
  subscribeServerRam(serverId: number, handler: (message: WsServerMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void {
    this.client.listenReconnect(reconnectHandler)
    this.client.listen(MetricEventEnum.SERVER_RAM_METRIC, handler)
    this.client.subscribe(MetricEventEnum.SUBSCRIBE_SERVER_RAM, {
      server_id: serverId
    })
  }

  /** {@inheritDoc IWsMetricsApiService.unsubscribeServerRam} */
  unsubscribeServerRam(serverId: number, handler: (message: WsServerMessageEntity<MetricEntity>) => void, reconnectHandler: () => void): void {
    this.client.unlistenReconnect(reconnectHandler)
    this.client.unlisten(MetricEventEnum.SERVER_RAM_METRIC, handler)
    this.client.unsubscribe(MetricEventEnum.SUBSCRIBE_SERVER_RAM, MetricEventEnum.UNSUBSCRIBE_SERVER_RAM, {
      server_id: serverId
    })
  }
}