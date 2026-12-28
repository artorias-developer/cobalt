/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { LogEntity, WsMessageEntity, WsServerMessageEntity } from "@/types"

/**
 * Live log lines. The history comes from {@link IHttpLogsApiService}. Every subscribe needs an unsubscribe with
 * the same handler, usually in `onUnmounted`. Implemented by {@link WsLogsApiService}.
 */
export interface IWsLogsApiService {
  /**
   * Starts receiving new log lines of the dashboard.
   *
   * @param handler - Called with every batch of lines.
   * @param reconnectHandler - Called after a lost connection is restored. The data sent meanwhile does not come again,
   *   so the history has to be loaded here.
   */
  subscribeHost(handler: (log: WsMessageEntity<LogEntity[]>) => void, reconnectHandler: () => void): void

  /**
   * Stops what {@link IWsLogsApiService.subscribeHost} started.
   *
   * @param handler - The same function that was passed on subscribe.
   * @param reconnectHandler - The same function that was passed on subscribe.
   */
  unsubscribeHost(handler: (log: WsMessageEntity<LogEntity[]>) => void, reconnectHandler: () => void): void

  /**
   * Starts receiving new console lines of a game server.
   *
   * @param serverId - Server ID.
   * @param handler - Called with every batch of lines. It gets the lines of all subscribed servers, check `server_id`.
   * @param reconnectHandler - Called after a lost connection is restored. The data sent meanwhile does not come again,
   *   so the history has to be loaded here.
   */
  subscribeServer(serverId: number, handler: (log: WsServerMessageEntity<LogEntity[]>) => void, reconnectHandler: () => void): void

  /**
   * Stops what {@link IWsLogsApiService.subscribeServer} started.
   *
   * @param serverId - Server ID.
   * @param handler - The same function that was passed on subscribe.
   * @param reconnectHandler - The same function that was passed on subscribe.
   */
  unsubscribeServer(serverId: number, handler: (log: WsServerMessageEntity<LogEntity[]>) => void, reconnectHandler: () => void): void
}