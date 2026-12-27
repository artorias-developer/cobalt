/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { PermissionEnum, type SortDirection } from "@/types"

/**
 * Query of {@link IHttpRolesApiService.getPage}. The backend fills in the values that are left out.
 */
export interface RolesPageRequest {
  page?: number
  search?: string
  sort_field?: "id" | "name" | "created_at" | "updated_at"
  sort_direction?: SortDirection
  limit?: number
}

/**
 * Request body of {@link IHttpRolesApiService.createOne}.
 */
export interface RoleCreateRequest {
  name: string
  permissions: PermissionEnum[]
}

/**
 * Request body of {@link IHttpRolesApiService.updateOne}. `permissions` replaces the whole list.
 */
export interface RoleUpdateRequest {
  name?: string
  permissions?: PermissionEnum[]
}