/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { LoaderEntity } from "@/types"

/**
 * Game that can be installed. `name` is the module name, the text for the user is in {@link GameModule}.
 */
export interface GameEntity {
  id: number
  name: string
  loaders: LoaderEntity[]
  created_at: string
  updated_at: string
}

/**
 * One page of {@link GameEntity} with the total count.
 */
export interface GamesPageEntity {
  games: GameEntity[]
  total: number
  page: number
  pages: number
}
