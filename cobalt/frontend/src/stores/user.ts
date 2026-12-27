/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { defineStore } from "pinia"
import { ref } from "vue"

import type { PermissionEnum, RoleEntity, UserEntity, UserMeEntity, SettingsEntity } from "@/types"

/**
 * The signed-in user. The permission checks here only hide what the user may not do,
 * the real check is always made by the backend.
 */
export const useUserStore = defineStore("user", () => {
  const user = ref<UserMeEntity | null>(null)

  /**
   * Stores the current user after loading, see {@link setupRouterGuard}.
   *
   * @param data - User with role and settings.
   */
  function setUser(data: UserMeEntity): void {
    user.value = data
  }

  /**
   * Applies changed data of the current user. Settings are kept, because {@link UserEntity} does not have them.
   * Does nothing when nobody is signed in.
   *
   * @param data - New data of the same user.
   */
  function updateUser(data: UserEntity): void {
    if (!user.value) return
    user.value = { ...user.value, ...data }
  }

  /**
   * Replaces the role with its permissions, see {@link setupRoleUpdateWatch}. Does nothing when nobody is signed in.
   *
   * @param role - New role.
   */
  function setUserRole(role: RoleEntity): void {
    if (!user.value) return
    user.value = { ...user.value, role }
  }

  /**
   * Replaces the settings. Theme, language and timezone follow by themselves, see {@link setupThemeWatch}.
   * Does nothing when nobody is signed in.
   *
   * @param settings - New settings.
   */
  function setUserSettings(settings: SettingsEntity): void {
    if (!user.value) return
    user.value = { ...user.value, settings }
  }

  /**
   * Forgets the user after signing out.
   */
  function clearUser(): void {
    user.value = null
  }

  /**
   * Checks a permission of the current user.
   *
   * @param permission - Permission to check.
   * @returns `true` if the role has it, `false` also when nobody is signed in.
   */
  function hasPermission(permission: PermissionEnum): boolean {
    if (!user.value) return false
    return user.value.role.permissions.includes(permission)
  }

  /**
   * Checks whether the current user has at least one of the permissions.
   *
   * @param permissions - Permissions to check.
   * @returns `true` if the role has one of them, `false` also when nobody is signed in.
   */
  function hasAnyPermission(permissions: PermissionEnum[]): boolean {
    const currentUser = user.value
    if (!currentUser) return false
    return permissions.some(permission => currentUser.role.permissions.includes(permission))
  }

  return { user, setUser, updateUser, setUserRole, setUserSettings, clearUser, hasPermission, hasAnyPermission }
})