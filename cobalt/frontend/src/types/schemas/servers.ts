/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { SortDirection } from "@/types"

/**
 * Query of {@link IHttpServersApiService.getPage}. The backend fills in the values that are left out.
 */
export interface ServersPageRequest {
  page?: number
  search?: string
  sort_field?: "id" | "name" | "game_id" | "loader_id" | "version" | "created_at" | "updated_at"
  sort_direction?: SortDirection
  limit?: number
}

/**
 * Request body of {@link IHttpServersApiService.createOne}.
 */
export interface ServerCreateRequest {
  name: string
  game_id: number
  loader_id: number
  version: string
}

/**
 * Request body of {@link IHttpServersApiService.updateOne}.
 */
export interface ServerUpdateRequest {
  name?: string
}

/**
 * Request body of {@link IHttpServersApiService.upgradeOne}.
 */
export interface ServerUpgradeRequest {
  version: string
}

/**
 * Request body of {@link IHttpServersApiService.execute}.
 */
export interface ServerExecuteRequest {
  command: string
}