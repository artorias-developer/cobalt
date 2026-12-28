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
 * Close code sent by the server when the session is no longer valid.
 */
const SESSION_EXPIRED_CLOSE_CODE = 4401

/**
 * Close codes after which the client must not try to reconnect.
 */
const NO_RECONNECT_CLOSE_CODES = new Set([SESSION_EXPIRED_CLOSE_CODE, 4403])

/**
 * {@link IWsClient} built on the WebSocket of the browser. It reconnects by itself, restores the subscriptions
 * and keeps the events sent while there is no connection.
 */
export class WebSocketClient implements IWsClient {
  private ws: WebSocket | null = null
  private handlers: Map<string, Set<MessageHandler>> = new Map()
  private reconnectTimeout: number = 3000
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null
  private pendingMessages: Array<{ event: string, data?: Record<string, unknown> }> = []
  private url: string = ""
  private subscriptions: Map<string, { event: string, data?: Record<string, unknown>, count: number }> = new Map()
  private shouldReconnect: boolean = false
  private sessionExpiredHandler: (() => void) | null = null
  private reconnectHandlers: Set<() => void> = new Set()
  private wasConnected: boolean = false

  /**
   * Cancels a planned reconnect, if there is one.
   */
  private clearReconnectTimer(): void {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }
  }

  /**
   * Closes the current socket. Its handlers are removed first, otherwise the close event would plan a reconnect.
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
   * Parses a message of the server. An invalid one is written to the console and skipped,
   * so it cannot break the messages after it.
   *
   * @param text - Message text.
   * @returns The message, or `null` if it is not a JSON object.
   */
  private parseMessage(text: string): Record<string, unknown> | null {
    try {
      const message = JSON.parse(text)

      if (message !== null && typeof message === "object") return message
    } catch {
      // Reported below together with valid JSON of a wrong type.
    }

    console.error("Invalid WebSocket message:", text)
    return null
  }

  /** {@inheritDoc IWsClient.connect} */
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

      if (this.wasConnected) this.reconnectHandlers.forEach(handler => handler())

      this.wasConnected = true
    }

    this.ws.onmessage = (event) => {
      const message = this.parseMessage(event.data)

      if (!message) return

      if (message.type === "message") {
        const handlers = this.handlers.get(message.event as string)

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

        if (event.code === SESSION_EXPIRED_CLOSE_CODE) this.sessionExpiredHandler?.()

        return
      }

      const timeout = event.code === RECONNECT_CLOSE_CODE ? 0 : this.reconnectTimeout
      this.reconnectTimer = setTimeout(() => {
        this.reconnectTimer = null
        this.connect(this.url)
      }, timeout)
    }
  }

  /** {@inheritDoc IWsClient.isConnected} */
  isConnected(): boolean {
    return (
      this.ws?.readyState === WebSocket.OPEN ||
      this.ws?.readyState === WebSocket.CONNECTING ||
      this.reconnectTimer !== null
    )
  }

  /** {@inheritDoc IWsClient.send} */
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
   * Builds the key two subscribers share when they need the same data.
   *
   * @param event - Subscribe event.
   * @param data - Payload of the subscription.
   * @returns Event and payload as one string.
   */
  private subscriptionKey(event: string, data?: Record<string, unknown>): string {
    return `${event}:${JSON.stringify(data ?? {})}`
  }

  /** {@inheritDoc IWsClient.subscribe} */
  subscribe(event: string, data?: Record<string, unknown>): void {
    const key = this.subscriptionKey(event, data)
    const subscription = this.subscriptions.get(key)

    if (subscription) {
      subscription.count++
      return
    }

    this.subscriptions.set(key, { event, data, count: 1 })

    // Without a connection it is sent by `onopen`, like every active subscription.
    if (this.ws?.readyState === WebSocket.OPEN) this.send(event, data)
  }

  /** {@inheritDoc IWsClient.unsubscribe} */
  unsubscribe(subscribeEvent: string, unsubscribeEvent: string, data?: Record<string, unknown>): void {
    const key = this.subscriptionKey(subscribeEvent, data)
    const subscription = this.subscriptions.get(key)

    if (!subscription) return

    subscription.count--

    if (subscription.count > 0) return

    this.subscriptions.delete(key)

    // A new connection starts without subscriptions, so there is nothing to cancel later.
    if (this.ws?.readyState === WebSocket.OPEN) this.send(unsubscribeEvent, data)
  }

  /** {@inheritDoc IWsClient.listen} */
  listen<T>(event: string, handler: MessageHandler<T>): void {
    if (!this.handlers.has(event)) {
      this.handlers.set(event, new Set())
    }
    // The server sends the type the subscriber expects for this event, the client cannot check it.
    this.handlers.get(event)!.add(handler as MessageHandler)
  }

  /** {@inheritDoc IWsClient.unlisten} */
  unlisten<T>(event: string, handler: MessageHandler<T>): void {
    const handlers = this.handlers.get(event)
    if (handlers) {
      handlers.delete(handler as MessageHandler)
    }
  }

  /** {@inheritDoc IWsClient.listenReconnect} */
  listenReconnect(handler: () => void): void {
    this.reconnectHandlers.add(handler)
  }

  /** {@inheritDoc IWsClient.unlistenReconnect} */
  unlistenReconnect(handler: () => void): void {
    this.reconnectHandlers.delete(handler)
  }

  /** {@inheritDoc IWsClient.onSessionExpired} */
  onSessionExpired(handler: () => void): void {
    this.sessionExpiredHandler = handler
  }

  /** {@inheritDoc IWsClient.disconnect} */
  disconnect(): void {
    this.shouldReconnect = false
    this.wasConnected = false
    this.clearReconnectTimer()
    this.closeSocket()
    this.pendingMessages = []
  }
}