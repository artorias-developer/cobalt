/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type {
  RoleEntity,
  RolesPageEntity,
  RolesPageRequest,
  RoleCreateRequest,
  RoleUpdateRequest
} from "@/types"

/**
 * Roles and their permissions ({@link PermissionEnum}). Implemented by {@link HttpRolesApiService}.
 */
export interface IHttpRolesApiService {
  /**
   * Gets one page of roles.
   *
   * @param params - Page, search and sorting.
   * @returns Roles of the page and the page count.
   */
  getPage(params: RolesPageRequest): Promise<RolesPageEntity>

  /**
   * Gets a role with its permissions.
   *
   * @param roleId - Role ID.
   * @returns The role.
   */
  getOne(roleId: number): Promise<RoleEntity>

  /**
   * Creates a role.
   *
   * @param data - Name and permissions.
   * @returns The created role.
   */
  createOne(data: RoleCreateRequest): Promise<RoleEntity>

  /**
   * Changes a role. Users who have it get the new permissions at once, see {@link setupRoleUpdateWatch}.
   *
   * @param roleId - Role ID.
   * @param data - New values; a value that is left out does not change.
   * @returns The changed role.
   */
  updateOne(roleId: number, data: RoleUpdateRequest): Promise<RoleEntity>

  /**
   * Deletes a role. The backend refuses while a user still has it.
   *
   * @param roleId - Role ID.
   */
  deleteOne(roleId: number): Promise<void>

  /**
   * Deletes several roles in one request.
   *
   * @param ids - Role IDs.
   */
  deleteMany(ids: number[]): Promise<void>
}