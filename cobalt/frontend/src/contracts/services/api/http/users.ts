/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type {
  UserEntity,
  UserMeEntity,
  UsersPageEntity,
  UsersPageRequest,
  UserCreateRequest,
  UserUpdateRequest
} from "@/types"

/**
 * Users of the dashboard. Implemented by {@link HttpUsersApiService}.
 */
export interface IHttpUsersApiService {
  /**
   * Gets the current user with the role and the settings. The router calls it on the first page to find out
   * whether there is a valid session, see {@link setupRouterGuard}.
   *
   * @returns The current user.
   */
  getMe(): Promise<UserMeEntity>

  /**
   * Gets one page of users.
   *
   * @param params - Page, search and sorting.
   * @returns Users of the page and the page count.
   */
  getPage(params: UsersPageRequest): Promise<UsersPageEntity>

  /**
   * Gets a user with the role.
   *
   * @param userId - User ID.
   * @returns The user.
   */
  getOne(userId: number): Promise<UserEntity>

  /**
   * Creates a user.
   *
   * @param data - Login, password and role.
   * @returns The created user.
   */
  createOne(data: UserCreateRequest): Promise<UserEntity>

  /**
   * Changes a user. A new password ends all sessions of this user.
   *
   * @param userId - User ID.
   * @param data - New values; a value that is left out does not change.
   * @returns The changed user.
   */
  updateOne(userId: number, data: UserUpdateRequest): Promise<UserEntity>

  /**
   * Deletes a user and ends all sessions of this user.
   *
   * @param userId - User ID.
   */
  deleteOne(userId: number): Promise<void>

  /**
   * Deletes several users in one request.
   *
   * @param ids - User IDs.
   */
  deleteMany(ids: number[]): Promise<void>
}