/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { WsLogsApiService } from "@/services"
import type { IWsClient, IWsLogsApiService } from "@/contracts"

/**
 * Creates the {@link WsLogsApiService} of the application. Called once by {@link setupProviders}.
 *
 * @param client - WebSocket client shared by all live data.
 * @returns The new instance.
 */
export function createWsLogsApiService(client: IWsClient): IWsLogsApiService {
  return new WsLogsApiService(client)
}