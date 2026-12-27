/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { ServerStateEntity, WsMessageEntity } from "@/types"

/**
 * Live states of the game servers: installation, upgrade and deletion progress, start and stop.
 * Implemented by {@link WsServersApiService}.
 */
export interface IWsServersApiService {
  /**
   * Starts receiving the state changes of all servers.
   *
   * @param handler - Called with every change. A change carries only the fields that are different.
   */
  subscribeStates(handler: (states: WsMessageEntity<ServerStateEntity>) => void): void

  /**
   * Stops what {@link IWsServersApiService.subscribeStates} started.
   *
   * @param handler - The same function that was passed on subscribe.
   */
  unsubscribeStates(handler: (states: WsMessageEntity<ServerStateEntity>) => void): void
}