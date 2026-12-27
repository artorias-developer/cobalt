/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { LogEntity } from "@/types"

/**
 * Log history. New lines come through {@link IWsLogsApiService}, both are put together by {@link LiveLogsJoiner}.
 * Implemented by {@link HttpLogsApiService}.
 */
export interface IHttpLogsApiService {
  /**
   * Gets the latest log lines of the dashboard itself.
   *
   * @returns Lines from old to new.
   */
  getHostAll(): Promise<LogEntity[]>

  /**
   * Gets the latest console lines of a game server.
   *
   * @param serverId - Server ID.
   * @returns Lines from old to new.
   */
  getServerAll(serverId: number): Promise<LogEntity[]>
}