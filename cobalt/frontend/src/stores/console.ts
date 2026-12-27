//  Copyright (C) 2026 Artorias
//  Author: Artorias
//  Repository: https://github.com/artorias-developer/cobalt
//  SPDX-License-Identifier: AGPL-3.0-or-later

import { defineStore } from "pinia"
import { ref } from "vue"

const MAX_HISTORY = 20
const STORAGE_KEY_PREFIX = "console-history"

/**
 * Console input of one server: earlier commands, the position in them (`-1` when none is selected) and the text
 * that was typed before going through them.
 */
interface ConsoleState {
  history: string[]
  index: number
  draft: string
}

/**
 * Command history of the server consoles, like in a terminal. The commands are kept in `localStorage`
 * for every server and stay after a reload.
 */
export const useServerConsoleStore = defineStore("serverConsole", () => {
  const consoles = ref<Map<number, ConsoleState>>(new Map())

  /**
   * Builds the `localStorage` key of a server.
   *
   * @param serverId - Server ID.
   * @returns Key of the command history.
   */
  function storageKey(serverId: number): string {
    return `${STORAGE_KEY_PREFIX}:${serverId}`
  }

  /**
   * Gets the state of a server. On the first call it reads the history from `localStorage`; a broken value is ignored.
   *
   * @param serverId - Server ID.
   * @returns State that can be changed.
   */
  function ensure(serverId: number): ConsoleState {
    if (!consoles.value.has(serverId)) {
      let history: string[] = []

      try {
        const raw = localStorage.getItem(storageKey(serverId))
        history = raw ? JSON.parse(raw) : []
      } catch {
        history = []
      }

      consoles.value.set(serverId, {
        history,
        index: -1,
        draft: ""
      })
    }
    return consoles.value.get(serverId)!
  }

  /**
   * Writes the history of a server to `localStorage`. Without storage it lives until the page is closed.
   *
   * @param serverId - Server ID.
   */
  function persist(serverId: number): void {
    try {
      localStorage.setItem(storageKey(serverId), JSON.stringify(ensure(serverId).history))
    } catch {
      // Ignore storage errors (quota exceeded, disabled, etc.)
    }
  }

  /**
   * Gets the commands sent to a server.
   *
   * @param serverId - Server ID.
   * @returns Commands from old to new.
   */
  function getHistory(serverId: number): string[] {
    return ensure(serverId).history
  }

  /**
   * Adds a sent command to the history. An empty command and a repeat of the last one are not added, only the latest
   * {@link MAX_HISTORY} commands are kept.
   *
   * @param serverId - Server ID.
   * @param value - Command as it was typed.
   */
  function push(serverId: number, value: string): void {
    const trimmed = value.trim()
    if (!trimmed) return

    const state = ensure(serverId)
    const last = state.history[state.history.length - 1]
    if (last === trimmed) return

    state.history.push(trimmed)

    if (state.history.length > MAX_HISTORY) {
      state.history = state.history.slice(-MAX_HISTORY)
    }

    persist(serverId)
  }

  /**
   * Goes to the previous command (arrow up). The first step remembers the typed text,
   * so {@link useServerConsoleStore.navigateDown} can bring it back.
   *
   * @param serverId - Server ID.
   * @param currentValue - Text in the input now.
   * @returns Command to show, or `null` if there is none.
   */
  function navigateUp(serverId: number, currentValue: string): string | null {
    const state = ensure(serverId)
    if (state.history.length === 0) return null

    if (state.index === -1) {
      state.draft = currentValue
      state.index = state.history.length - 1
    } else if (state.index > 0) {
      state.index -= 1
    }

    return state.history[state.index] ?? null
  }

  /**
   * Goes to the next command (arrow down). After the newest one it returns the text typed before the navigation.
   *
   * @param serverId - Server ID.
   * @returns Text to show, or `null` if no command is selected.
   */
  function navigateDown(serverId: number): string | null {
    const state = ensure(serverId)
    if (state.index === -1) return null

    if (state.index < state.history.length - 1) {
      state.index += 1
      return state.history[state.index] ?? null
    }

    state.index = -1
    return state.draft
  }

  /**
   * Leaves the history: the next arrow up starts from the newest command again.
   *
   * @param serverId - Server ID.
   */
  function resetNavigation(serverId: number): void {
    const state = ensure(serverId)
    state.index = -1
    state.draft = ""
  }

  /**
   * Deletes the history of a server, also from `localStorage`.
   *
   * @param serverId - Server ID.
   */
  function clear(serverId: number): void {
    consoles.value.delete(serverId)

    try {
      localStorage.removeItem(storageKey(serverId))
    } catch {
      // Ignore storage errors (quota exceeded, disabled, etc.)
    }
  }

  return {
    consoles,
    getHistory,
    push,
    navigateUp,
    navigateDown,
    resetNavigation,
    clear
  }
})