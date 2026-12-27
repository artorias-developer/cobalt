/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { RoleEntity, SettingsEntity } from "@/types"

/**
 * User in the list of users, without the personal settings.
 */
export interface UserEntity {
  id: number
  login: string
  role: RoleEntity
  created_at: string
  updated_at: string
}

/**
 * Signed-in user with the settings, kept in {@link useUserStore}.
 */
export interface UserMeEntity {
  id: number
  login: string
  role: RoleEntity
  settings: SettingsEntity
  created_at: string
  updated_at: string
}

/**
 * One page of {@link UserEntity} with the total count.
 */
export interface UsersPageEntity {
  users: UserEntity[]
  total: number
  page: number
  pages: number
}