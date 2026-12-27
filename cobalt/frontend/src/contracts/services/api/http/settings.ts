/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { SettingsEntity, SettingsUpdateRequest } from "@/types"

/**
 * Personal settings of the user and maintenance of the dashboard. Implemented by {@link HttpSettingsApiService}.
 */
export interface IHttpSettingsApiService {
  /**
   * Changes the theme, language or timezone of the current user.
   *
   * @param data - New values; a value that is left out does not change.
   * @returns All settings after the change.
   */
  updateMe(data: SettingsUpdateRequest): Promise<SettingsEntity>

  /**
   * Clears the cache of the dashboard. Sessions are kept, nobody is signed out.
   *
   * @returns Empty promise.
   * /
   */
  clearCache(): Promise<void>

  /**
   * Removes containers, images and files on the host that belong to no server.
   *
   * @returns Empty promise.
   * /
   */
  clearContainers(): Promise<void>
}