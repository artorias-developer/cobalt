/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IWsClient, IWsServersApiService } from "@/contracts"
import { ServerEventEnum } from "@/types"
import type { ServerStateEntity, WsMessageEntity } from "@/types"

/**
 * Server state events over the shared {@link IWsClient}, see {@link IWsServersApiService}.
 */
export class WsServersApiService implements IWsServersApiService {
  private readonly client: IWsClient

  constructor(client: IWsClient) {
    this.client = client
  }

  /** {@inheritDoc IWsServersApiService.subscribeStates} */
  subscribeStates(
    handler: (states: WsMessageEntity<ServerStateEntity>) => void,
    reconnectHandler: () => void
  ): void {
    this.client.listenReconnect(reconnectHandler)
    this.client.listen(ServerEventEnum.SERVER_STATE, handler)
    this.client.subscribe(ServerEventEnum.SUBSCRIBE_STATES)
  }

  /** {@inheritDoc IWsServersApiService.unsubscribeStates} */
  unsubscribeStates(
    handler: (states: WsMessageEntity<ServerStateEntity>) => void,
    reconnectHandler: () => void
  ): void {
    this.client.unlistenReconnect(reconnectHandler)
    this.client.unlisten(ServerEventEnum.SERVER_STATE, handler)
    this.client.unsubscribe(ServerEventEnum.SUBSCRIBE_STATES, ServerEventEnum.UNSUBSCRIBE_STATES)
  }
}