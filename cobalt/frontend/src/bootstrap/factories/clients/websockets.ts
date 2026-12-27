/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { WebSocketClient } from "@/clients"
import type { IWsClient } from "@/contracts"

/**
 * Creates the {@link WebSocketClient} of the application. Called once by {@link setupProviders}.
 *
 * @returns The new instance.
 */
export function createWebSocketClient(): IWsClient {
  return new WebSocketClient()
}