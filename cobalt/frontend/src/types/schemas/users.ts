/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { SortDirection } from "@/types"

/**
 * Query of {@link IHttpUsersApiService.getPage}. The backend fills in the values that are left out.
 */
export interface UsersPageRequest {
  page?: number
  search?: string
  sort_field?: "id" | "login" | "role_id" | "created_at" | "updated_at"
  sort_direction?: SortDirection
  limit?: number
}

/**
 * Request body of {@link IHttpUsersApiService.createOne}.
 */
export interface UserCreateRequest {
  login: string
  password: string
  role_id: number
}

/**
 * Request body of {@link IHttpUsersApiService.updateOne}.
 */
export interface UserUpdateRequest {
  login?: string
  password?: string
  role_id?: number
}