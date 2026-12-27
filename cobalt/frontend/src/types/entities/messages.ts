/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Message of the WebSocket server. `event` chooses the handlers, see {@link IWsClient.listen}.
 */
export interface WsMessageEntity<T> {
  type: "message"
  event: string
  data: T
}

/**
 * Message about one game server. Handlers get the messages of all subscribed servers and check `server_id`.
 */
export interface WsServerMessageEntity<T> extends WsMessageEntity<T> {
  server_id: number
}
