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
   */
  subscribeHost(handler: (log: WsMessageEntity<LogEntity[]>) => void): void

  /**
   * Stops what {@link IWsLogsApiService.subscribeHost} started.
   *
   * @param handler - The same function that was passed on subscribe.
   */
  unsubscribeHost(handler: (log: WsMessageEntity<LogEntity[]>) => void): void

  /**
   * Starts receiving new console lines of a game server.
   *
   * @param serverId - Server ID.
   * @param handler - Called with every batch of lines. It gets the lines of all subscribed servers, check `server_id`.
   */
  subscribeServer(serverId: number, handler: (log: WsServerMessageEntity<LogEntity[]>) => void): void

  /**
   * Stops what {@link IWsLogsApiService.subscribeServer} started.
   *
   * @param serverId - Server ID.
   * @param handler - The same function that was passed on subscribe.
   */
  unsubscribeServer(serverId: number, handler: (log: WsServerMessageEntity<LogEntity[]>) => void): void
}