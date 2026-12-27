/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type {
  ServerEntity,
  ServersPageEntity,
  ServerStatusEntity,
  ServersPageRequest,
  ServerCreateRequest,
  ServerUpdateRequest,
  ServerUpgradeRequest,
  ServerExecuteRequest
} from "@/types"

/**
 * Game servers and their containers. Long operations (install, upgrade, delete) only start here: their progress
 * comes through {@link IWsServersApiService}. Implemented by {@link HttpServersApiService}.
 */
export interface IHttpServersApiService {
  /**
   * Gets one page of servers.
   *
   * @param params - Page, search and sorting.
   * @returns Servers of the page and the page count.
   */
  getPage(params: ServersPageRequest): Promise<ServersPageEntity>

  /**
   * Gets a server with its game, loader and attributes.
   *
   * @param serverId - Server ID.
   * @returns The server.
   */
  getOne(serverId: number): Promise<ServerEntity>

  /**
   * Creates a server and puts its installation into the queue.
   *
   * @param data - Name, game, loader and version.
   * @returns The created server, not installed yet.
   */
  createOne(data: ServerCreateRequest): Promise<ServerEntity>

  /**
   * Changes a server. To change the version use {@link IHttpServersApiService.upgradeOne}.
   *
   * @param serverId - Server ID.
   * @param data - New values; a value that is left out does not change.
   * @returns The changed server.
   */
  updateOne(serverId: number, data: ServerUpdateRequest): Promise<ServerEntity>

  /**
   * Puts an upgrade of a server into the queue. A running server is stopped for the upgrade and started after it.
   *
   * @param serverId - Server ID.
   * @param data - Version to upgrade to.
   */
  upgradeOne(serverId: number, data: ServerUpgradeRequest): Promise<void>

  /**
   * Puts the deletion of a server with all its files into the queue.
   *
   * @param serverId - Server ID.
   */
  deleteOne(serverId: number): Promise<void>

  /**
   * Puts the deletion of several servers into the queue.
   *
   * @param ids - Server IDs.
   */
  deleteMany(ids: number[]): Promise<void>

  /**
   * Cancels a running installation or upgrade. A canceled installation leaves no files, a canceled upgrade keeps them.
   *
   * @param serverId - Server ID.
   */
  cancelOne(serverId: number): Promise<void>

  /**
   * Starts the container of a server.
   *
   * @param serverId - Server ID.
   */
  start(serverId: number): Promise<void>

  /**
   * Stops a server and waits until the game has saved the world, which may take up to a minute.
   *
   * @param serverId - Server ID.
   */
  stop(serverId: number): Promise<void>

  /**
   * Stops a server like {@link IHttpServersApiService.stop} and starts it again.
   *
   * @param serverId - Server ID.
   */
  restart(serverId: number): Promise<void>

  /**
   * Sends a command to the game console. The answer of the game appears in the logs.
   *
   * @param serverId - Server ID.
   * @param data - Command text.
   */
  execute(serverId: number, data: ServerExecuteRequest): Promise<void>

  /**
   * Gets the state of the container.
   *
   * @param serverId - Server ID.
   * @returns Whether the server is running and its port.
   */
  status(serverId: number): Promise<ServerStatusEntity>
}