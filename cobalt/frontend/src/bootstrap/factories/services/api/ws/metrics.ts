/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { WsMetricsApiService } from "@/services"
import type { IWsClient, IWsMetricsApiService } from "@/contracts"

/**
 * Creates the {@link WsMetricsApiService} of the application. Called once by {@link setupProviders}.
 *
 * @param client - WebSocket client shared by all live data.
 * @returns The new instance.
 */
export function createWsMetricsApiService(client: IWsClient): IWsMetricsApiService {
  return new WsMetricsApiService(client)
}