/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Callback that receives one message of an event. The message type is chosen by the subscriber,
 * see {@link IWsClient.listen}.
 */
type MessageHandler<T = unknown> = (message: T) => void

/**
 * WebSocket client shared by all live data of the dashboard: one connection carries every subscription.
 * Implemented by {@link WebSocketClient}, used through the services such as {@link IWsLogsApiService}.
 */
export interface IWsClient {
  /**
   * Opens the connection. A connection that is already open is closed first. When it is lost, the client
   * connects again by itself and restores all subscriptions, until {@link IWsClient.disconnect} is called.
   *
   * @param url - Address of the WebSocket endpoint, see {@link WS_URL}.
   */
  connect(url: string): void

  /**
   * Checks whether the client is connected or is on its way to connect again.
   *
   * @returns `true` if there is no need to call {@link IWsClient.connect}.
   */
  isConnected(): boolean

  /**
   * Sends an event to the server. While the client is connecting the event waits in a queue and is sent after it;
   * after {@link IWsClient.disconnect} the event is dropped.
   *
   * @param event - Name of the event.
   * @param data - Payload of the event.
   */
  send(event: string, data?: Record<string, unknown>): void

  /**
   * Subscribes to live data. Subscriptions are counted per event and payload: the server is asked only once,
   * however many components need the same data. They are sent again after a reconnect.
   *
   * @param event - Name of the subscribe event.
   * @param data - Payload that narrows the subscription, for example the server ID.
   */
  subscribe(event: string, data?: Record<string, unknown>): void

  /**
   * Gives up one subscription made with {@link IWsClient.subscribe}. The server is told only when the last
   * subscriber with the same event and payload leaves.
   *
   * @param subscribeEvent - Event the subscription was made with.
   * @param unsubscribeEvent - Event that tells the server to stop sending.
   * @param data - Payload, the same as on subscribe.
   */
  unsubscribe(subscribeEvent: string, unsubscribeEvent: string, data?: Record<string, unknown>): void

  /**
   * Registers a callback for the messages of an event. It only receives messages, the data itself has to be
   * requested with {@link IWsClient.subscribe}.
   *
   * @param event - Name of the event to listen for.
   * @param handler - Callback called with every message of this event.
   */
  listen<T>(event: string, handler: MessageHandler<T>): void

  /**
   * Removes a callback registered with {@link IWsClient.listen}.
   *
   * @param event - Name of the event.
   * @param handler - The same function that was registered; another function with the same code is not found.
   */
  unlisten<T>(event: string, handler: MessageHandler<T>): void

  /**
   * Registers a callback for a restored connection. The events sent while there was no connection are lost, so the
   * data they change has to be loaded again. It is not called for the first connection.
   *
   * @param handler - Callback called after every reconnect, when the subscriptions are sent again.
   */
  listenReconnect(handler: () => void): void

  /**
   * Removes a callback registered with {@link IWsClient.listenReconnect}.
   *
   * @param handler - The same function that was registered.
   */
  unlistenReconnect(handler: () => void): void

  /**
   * Sets what happens when the server closes the connection because the session is no longer valid
   * (new password, deleted user, logout). The client does not connect again in this case.
   *
   * @param handler - Callback to call, replaces the previous one.
   */
  onSessionExpired(handler: () => void): void

  /**
   * Closes the connection for good: no reconnect follows and the waiting events are dropped. Subscriptions are kept
   * and restored by the next {@link IWsClient.connect}.
   */
  disconnect(): void
}

export type { MessageHandler }