/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IWsClient, MessageHandler } from "@/contracts"

/**
 * Close code sent by the server when the client must reconnect immediately
 * (e.g. after the user's role has changed).
 */
const RECONNECT_CLOSE_CODE = 4000

/**
 * Close codes after which the client must not try to reconnect
 * (e.g. the session is no longer valid).
 */
const NO_RECONNECT_CLOSE_CODES = new Set([4401, 4403])

/**
 * WebSocket client implementation using native WebSocket API.
 * Provides:
 * - Automatic reconnection
 * - Event-based subscriptions
 * - Message queuing while disconnected
 * - Multiple event handlers per event
 */
export class WebSocketClient implements IWsClient {
  private ws: WebSocket | null = null
  private handlers: Map<string, Set<MessageHandler>> = new Map()
  private reconnectTimeout: number = 3000
  private reconnectTimer: any = null
  private pendingMessages: Array<{ event: string, data?: Record<string, unknown> }> = []
  private url: string = ""
  private subscriptions: Map<string, { event: string, data?: Record<string, unknown>, count: number }> = new Map()
  private shouldReconnect: boolean = false

  /**
   * Clears the pending reconnect timer, if any.
   *
   * Parameters:
   * - null.
   *
   * Returns:
   * - void.
   */
  private clearReconnectTimer(): void {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }
  }

  /**
   * Detaches handlers from the current socket and closes it,
   * so its close event does not schedule a reconnect.
   *
   * Parameters:
   * - null.
   *
   * Returns:
   * - void.
   */
  private closeSocket(): void {
    if (!this.ws) return

    this.ws.onopen = null
    this.ws.onmessage = null
    this.ws.onerror = null
    this.ws.onclose = null
    this.ws.close()
    this.ws = null
  }

  /**
   * Connects to a WebSocket server at the given URL.
   *
   * Parameters:
   * - url: WebSocket server URL to connect to.
   *
   * Returns:
   * - void.
   */
  connect(url: string): void {
    this.clearReconnectTimer()
    this.closeSocket()

    this.url = url
    this.shouldReconnect = true
    this.ws = new WebSocket(url)

    this.ws.onopen = () => {
      console.log("WebSocket connected")

      this.subscriptions.forEach(({ event, data }) => {
        this.send(event, data)
      })

      while (this.pendingMessages.length > 0) {
        const msg = this.pendingMessages.shift()!
        this.send(msg.event, msg.data)
      }
    }

    this.ws.onmessage = (event) => {
      const message = JSON.parse(event.data)

      if (message.type === "message") {
        const handlers = this.handlers.get(message.event)

        if (handlers) {
          handlers.forEach(handler => handler(message))
        }
      } else if (message.type === "error") {
        console.error(`WebSocket error [${message.code}]: ${message.data}`)
      }
    }

    this.ws.onerror = (error) => {
      console.error("WebSocket error:", error)
    }

    this.ws.onclose = (event) => {
      console.log(`WebSocket closed [${event.code}]: ${event.reason}`)
      this.ws = null

      if (!this.shouldReconnect || NO_RECONNECT_CLOSE_CODES.has(event.code)) {
        this.shouldReconnect = false
        return
      }

      const timeout = event.code === RECONNECT_CLOSE_CODE ? 0 : this.reconnectTimeout
      this.reconnectTimer = setTimeout(() => {
        this.reconnectTimer = null
        this.connect(this.url)
      }, timeout)
    }
  }

  /**
   * Returns whether the WebSocket is currently connected.
   *
   * Parameters:
   * - null.
   *
   * Returns:
   * - boolean: `true` if connected, `false` otherwise.
   */
  isConnected(): boolean {
    return (
      this.ws?.readyState === WebSocket.OPEN ||
      this.ws?.readyState === WebSocket.CONNECTING ||
      this.reconnectTimer !== null
    )
  }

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
  send(event: string, data?: Record<string, unknown>): void {
    const message = {
      type: "action",
      event: event,
      data: data || {}
    }

    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message))
    } else if (this.shouldReconnect) {
      this.pendingMessages.push({event, data})
    }
  }

  /**
   * Builds the key of a subscription from its subscribe event and payload.
   *
   * Parameters:
   * - event: The subscribe event name.
   * - data?: Optional subscription payload.
   *
   * Returns:
   * - string: Subscription key.
   */
  private subscriptionKey(event: string, data?: Record<string, unknown>): string {
    return `${event}:${JSON.stringify(data ?? {})}`
  }

  /**
   * Subscribes to a server-side event. Subscriptions are counted per event and payload: the subscribe message is
   * sent only for the first subscriber, and active subscriptions are re-sent after a reconnect.
   *
   * Parameters:
   * - event: The name of the event to subscribe to.
   * - data?: Optional payload for the subscription.
   *
   * Returns:
   * - void.
   */
  subscribe(event: string, data?: Record<string, unknown>): void {
    const key = this.subscriptionKey(event, data)
    const subscription = this.subscriptions.get(key)

    if (subscription) {
      subscription.count++
      return
    }

    this.subscriptions.set(key, { event, data, count: 1 })
    this.send(event, data)
  }

  /**
   * Unsubscribes from a server-side event. The unsubscribe message is sent only when the last subscriber with the
   * same subscribe event and payload leaves.
   *
   * Parameters:
   * - subscribeEvent: The event the subscription was created with.
   * - unsubscribeEvent: The name of the event to unsubscribe with.
   * - data?: Optional payload, the same as on subscribe.
   *
   * Returns:
   * - void.
   */
  unsubscribe(subscribeEvent: string, unsubscribeEvent: string, data?: Record<string, unknown>): void {
    const key = this.subscriptionKey(subscribeEvent, data)
    const subscription = this.subscriptions.get(key)

    if (!subscription) return

    subscription.count--

    if (subscription.count > 0) return

    this.subscriptions.delete(key)
    this.send(unsubscribeEvent, data)
  }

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
  listen<T>(event: string, handler: MessageHandler<T>): void {
    if (!this.handlers.has(event)) {
      this.handlers.set(event, new Set())
    }
    this.handlers.get(event)!.add(handler)
  }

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
  unlisten<T>(event: string, handler: MessageHandler<T>): void {
    const handlers = this.handlers.get(event)
    if (handlers) {
      handlers.delete(handler)
    }
  }

  /**
   * Disconnects from the WebSocket server and disables automatic reconnection.
   *
   * Parameters:
   * - null.
   *
   * Returns:
   * - void.
   */
  disconnect(): void {
    this.shouldReconnect = false
    this.clearReconnectTimer()
    this.closeSocket()
    this.pendingMessages = []
  }
}