/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Way to run a game, for example vanilla or a mod loader, with the versions it can install.
 */
export interface LoaderEntity {
  id: number
  game_id: number
  name: string
  versions: string[]
  created_at: string
  updated_at: string
}