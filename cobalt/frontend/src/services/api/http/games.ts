/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IHttpClient, IHttpGamesApiService } from "@/contracts"
import type { GameEntity, GamesPageEntity, GamesPageRequest } from "@/types"

/**
 * Requests of `/api/v1/games`, see {@link IHttpGamesApiService}.
 */
export class HttpGamesApiService implements IHttpGamesApiService {
  private readonly prefix = "/api/v1/games"
  private readonly client: IHttpClient

  constructor(client: IHttpClient) {
    this.client = client
  }

  /** {@inheritDoc IHttpGamesApiService.getPage} */
  async getPage(params: GamesPageRequest): Promise<GamesPageEntity> {
    return this.client.get<GamesPageEntity>(`${this.prefix}/`, { params })
  }

  /** {@inheritDoc IHttpGamesApiService.getOne} */
  async getOne(gameId: number): Promise<GameEntity> {
    return this.client.get<GameEntity>(`${this.prefix}/${gameId}`)
  }
}