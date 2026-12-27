/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { WsServersApiService } from "@/services"
import type { IWsClient, IWsServersApiService } from "@/contracts"

/**
 * Creates the {@link WsServersApiService} of the application. Called once by {@link setupProviders}.
 *
 * @param client - WebSocket client shared by all live data.
 * @returns The new instance.
 */
export function createWsServersApiService(client: IWsClient): IWsServersApiService {
  return new WsServersApiService(client)
}