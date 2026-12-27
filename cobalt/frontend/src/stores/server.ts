/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { defineStore } from "pinia"
import { ref } from "vue"

import { ServerStateEnum } from "@/types"
import type { ServerEntity, ServerStatusEntity } from "@/types"

/**
 * Data of an opened server that several blocks of its page share.
 */
interface ServerState {
  server: ServerEntity | null
  status: ServerStatusEntity | null
  hostname: string | null
  loaderVersions: string[]
}

/**
 * Opened servers. The page loads the data once and the blocks read it from here; live events
 * ({@link IWsServersApiService}) change it in place.
 */
export const useServerStore = defineStore("server", () => {
  const servers = ref<Map<number, ServerState>>(new Map())

  /**
   * Gets the state of a server, an empty one on the first call.
   *
   * @param serverId - Server ID.
   * @returns State that can be changed.
   */
  function ensure(serverId: number): ServerState {
    if (!servers.value.has(serverId)) {
      servers.value.set(serverId, {
        server: null,
        status: null,
        hostname: null,
        loaderVersions: []
      })
    }
    return servers.value.get(serverId)!
  }

  /**
   * Gets a server.
   *
   * @param serverId - Server ID.
   * @returns The server, or `null` until it is loaded.
   */
  function getServer(serverId: number): ServerEntity | null {
    return ensure(serverId).server
  }

  /**
   * Stores a loaded server.
   *
   * @param serverId - Server ID.
   * @param server - The server, or `null` to forget it.
   */
  function setServer(serverId: number, server: ServerEntity | null): void {
    ensure(serverId).server = server
  }

  /**
   * Gets the container status of a server.
   *
   * @param serverId - Server ID.
   * @returns The status, or `null` until it is loaded.
   */
  function getStatus(serverId: number): ServerStatusEntity | null {
    return ensure(serverId).status
  }

  /**
   * Stores the container status of a server.
   *
   * @param serverId - Server ID.
   * @param status - The status, or `null` to forget it.
   */
  function setStatus(serverId: number, status: ServerStatusEntity | null): void {
    ensure(serverId).status = status
  }

  /**
   * Gets the lifecycle state of a server (installation, ready, deletion and so on).
   *
   * @param serverId - Server ID.
   * @returns The state, or `undefined` until the server is loaded.
   */
  function getState(serverId: number): ServerStateEnum | undefined {
    return ensure(serverId).server?.state
  }

  /**
   * Changes the lifecycle state, for example after a live event. Does nothing until the server is loaded:
   * the request in progress will bring the new state itself.
   *
   * @param serverId - Server ID.
   * @param state - New state.
   */
  function setState(serverId: number, state: ServerStateEnum): void {
    const s = ensure(serverId)
    if (!s.server) return
    s.server = { ...s.server, state }
  }

  /**
   * Gets the installed game version.
   *
   * @param serverId - Server ID.
   * @returns The version, or `undefined` until the server is loaded.
   */
  function getVersion(serverId: number): string | undefined {
    return ensure(serverId).server?.version
  }

  /**
   * Changes the version after an upgrade. Does nothing until the server is loaded.
   *
   * @param serverId - Server ID.
   * @param version - New version.
   */
  function setVersion(serverId: number, version: string): void {
    const state = ensure(serverId)
    if (!state.server) return
    state.server = { ...state.server, version }
  }

  /**
   * Changes whether the server is running. Does nothing until the status is loaded.
   *
   * @param serverId - Server ID.
   * @param running - `true` if the container is running.
   */
  function setRunning(serverId: number, running: boolean): void {
    const state = ensure(serverId)
    if (!state.status) return
    state.status = { ...state.status, running }
  }

  /**
   * Changes the port players connect to. Does nothing until the status is loaded.
   *
   * @param serverId - Server ID.
   * @param port - The port, or `null` if the server is not running.
   */
  function setPort(serverId: number, port: number | null): void {
    const state = ensure(serverId)
    if (!state.status) return
    state.status = { ...state.status, port }
  }

  /**
   * Gets the address players connect to.
   *
   * @param serverId - Server ID.
   * @returns Host name, or `null` until it is set.
   */
  function getHostname(serverId: number): string | null {
    return ensure(serverId).hostname
  }

  /**
   * Stores the address players connect to.
   *
   * @param serverId - Server ID.
   * @param hostname - Host name without a port.
   */
  function setHostname(serverId: number, hostname: string): void {
    ensure(serverId).hostname = hostname
  }

  /**
   * Gets the versions the server can be upgraded to.
   *
   * @param serverId - Server ID.
   * @returns Versions of the loader, the newest first; empty until they are loaded.
   */
  function getLoaderVersions(serverId: number): string[] {
    return ensure(serverId).loaderVersions
  }

  /**
   * Stores the versions the server can be upgraded to.
   *
   * @param serverId - Server ID.
   * @param versions - Versions of the loader, the newest first.
   */
  function setLoaderVersions(serverId: number, versions: string[]): void {
    ensure(serverId).loaderVersions = versions
  }

  /**
   * Forgets everything about a server.
   *
   * @param serverId - Server ID.
   */
  function clear(serverId: number): void {
    servers.value.delete(serverId)
  }

  return {
    servers,
    getServer,
    setServer,
    getStatus,
    setStatus,
    getState,
    setState,
    getVersion,
    setVersion,
    setRunning,
    setPort,
    getHostname,
    setHostname,
    getLoaderVersions,
    setLoaderVersions,
    clear
  }
})