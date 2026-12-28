/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IWsClient, IWsLogsApiService } from "@/contracts"
import { LogEventEnum } from "@/types"
import type { LogEntity, WsMessageEntity, WsServerMessageEntity } from "@/types"

/**
 * Log events ({@link LogEventEnum}) over the shared {@link IWsClient}, see {@link IWsLogsApiService}.
 */
export class WsLogsApiService implements IWsLogsApiService {
  private readonly client: IWsClient

  constructor(client: IWsClient) {
    this.client = client
  }

  /** {@inheritDoc IWsLogsApiService.subscribeHost} */
  subscribeHost(handler: (message: WsMessageEntity<LogEntity[]>) => void, reconnectHandler: () => void): void {
    this.client.listenReconnect(reconnectHandler)
    this.client.listen(LogEventEnum.HOST_LOG, handler)
    this.client.subscribe(LogEventEnum.SUBSCRIBE_HOST)
  }

  /** {@inheritDoc IWsLogsApiService.unsubscribeHost} */
  unsubscribeHost(handler: (message: WsMessageEntity<LogEntity[]>) => void, reconnectHandler: () => void): void {
    this.client.unlistenReconnect(reconnectHandler)
    this.client.unlisten(LogEventEnum.HOST_LOG, handler)
    this.client.unsubscribe(LogEventEnum.SUBSCRIBE_HOST, LogEventEnum.UNSUBSCRIBE_HOST)
  }

  /** {@inheritDoc IWsLogsApiService.subscribeServer} */
  subscribeServer(serverId: number, handler: (message: WsServerMessageEntity<LogEntity[]>) => void, reconnectHandler: () => void): void {
    this.client.listenReconnect(reconnectHandler)
    this.client.listen(LogEventEnum.SERVER_LOG, handler)
    this.client.subscribe(LogEventEnum.SUBSCRIBE_SERVER, {
      server_id: serverId
    })
  }

  /** {@inheritDoc IWsLogsApiService.unsubscribeServer} */
  unsubscribeServer(serverId: number, handler: (message: WsServerMessageEntity<LogEntity[]>) => void, reconnectHandler: () => void): void {
    this.client.unlistenReconnect(reconnectHandler)
    this.client.unlisten(LogEventEnum.SERVER_LOG, handler)
    this.client.unsubscribe(LogEventEnum.SUBSCRIBE_SERVER, LogEventEnum.UNSUBSCRIBE_SERVER, {
      server_id: serverId
    })
  }
}