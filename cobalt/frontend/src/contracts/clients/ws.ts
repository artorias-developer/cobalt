/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

type MessageHandler<T = any> = (message: T) => void

/**
 * Interface for WebSocket client operations.
 * Defines contract for real-time bidirectional communication.
 * Implementation-agnostic - not tied to any specific WebSocket library.
 */
export interface IWsClient {
  /**
   * Connects to a WebSocket server at the given URL.
   *
   * Parameters:
   * - url: WebSocket server URL to connect to.
   *
   * Returns:
   * - void.
   */
  connect(url: string): void

  /**
   * Returns whether the WebSocket is currently connected.
   *
   * Parameters:
   * - null.
   *
   * Returns:
   * - boolean: `true` if connected, `false` otherwise.
   */
  isConnected(): boolean

  /**
   * Sends an action message to the WebSocket server.
   *
   * Parameters:
   * - event: The name of the event to send.
   * - data?: Optional payload for the event.
   *
   * Returns:
   * - void.
   */
  send(event: string, data?: Record<string, unknown>): void

  /**
   * Subscribes to a server-side event. Subscriptions are counted per event and payload and re-sent after a
   * reconnect.
   *
   * Parameters:
   * - event: The name of the event to subscribe to.
   * - data?: Optional payload for the subscription.
   *
   * Returns:
   * - void.
   */
  subscribe(event: string, data?: Record<string, unknown>): void

  /**
   * Unsubscribes from a server-side event once the last subscriber with the same event and payload leaves.
   *
   * Parameters:
   * - subscribeEvent: The event the subscription was created with.
   * - unsubscribeEvent: The name of the event to unsubscribe with.
   * - data?: Optional payload, the same as on subscribe.
   *
   * Returns:
   * - void.
   */
  unsubscribe(subscribeEvent: string, unsubscribeEvent: string, data?: Record<string, unknown>): void

  /**
   * Registers a handler function for a specific event.
   *
   * Parameters:
   * - event: The event name to listen for.
   * - handler: A callback to execute when the event is received.
   *
   * Returns:
   * - void.
   */
  listen<T>(event: string, handler: MessageHandler<T>): void

  /**
   * Removes a previously registered handler for a specific event.
   *
   * Parameters:
   * - event: The event name.
   * - handler: The handler to remove.
   *
   * Returns:
   * - void.
   */
  unlisten<T>(event: string, handler: MessageHandler<T>): void

  /**
   * Disconnects from the WebSocket server.
   *
   * Parameters:
   * - null.
   *
   * Returns:
   * - void.
   */
  disconnect(): void
}

export type { MessageHandler }