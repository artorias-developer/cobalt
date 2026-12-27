/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type {
  GameEntity,
  LoaderEntity,
  AttributeEntity,
  ServerStateEnum
} from "@/types"

/**
 * Game server with its game, loader and attributes. Whether it is running is in {@link ServerStatusEntity}.
 */
export interface ServerEntity {
  id: number
  name: string
  version: string
  game: GameEntity
  loader: LoaderEntity
  attributes: AttributeEntity[]
  state: ServerStateEnum
  created_at: string
  updated_at: string
}

/**
 * One page of {@link ServerEntity} with the total count.
 */
export interface ServersPageEntity {
  servers: ServerEntity[]
  total: number
  page: number
  pages: number
}

/**
 * State of the container. `port` is `null` when players cannot connect.
 */
export interface ServerStatusEntity {
  running: boolean
  port: number | null
}

/**
 * Live change of a server. Only the changed fields are present; `deleted` comes last, when the server is gone.
 */
export interface ServerStateEntity {
  server_id: number
  state?: ServerStateEnum
  version?: string
  running?: boolean
  deleted?: boolean
}