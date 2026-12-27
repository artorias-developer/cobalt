/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Texts of a loader for the user.
 */
export type GameLoaderModule = {
  displayName: string
}

/**
 * How a game is shown. `loaders` are keyed by {@link LoaderEntity} names, a lower `sort_number` comes first.
 */
export type GameModule = {
  displayName: string
  icon: string
  loaders: Record<string, GameLoaderModule>
  sort_number: number
}

/**
 * All games, keyed by {@link GameEntity} names.
 */
export type GameModulesMap = Record<string, GameModule>