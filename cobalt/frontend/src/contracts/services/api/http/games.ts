/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { GameEntity, GamesPageEntity, GamesPageRequest } from "@/types"

/**
 * Games the dashboard can install, with their loaders and versions. Implemented by {@link HttpGamesApiService}.
 */
export interface IHttpGamesApiService {
  /**
   * Gets one page of games.
   *
   * @param params - Page, search and sorting.
   * @returns Games of the page and the page count.
   */
  getPage(params: GamesPageRequest): Promise<GamesPageEntity>

  /**
   * Gets a game with its loaders and their versions.
   *
   * @param gameId - Game ID.
   * @returns The game.
   */
  getOne(gameId: number): Promise<GameEntity>
}