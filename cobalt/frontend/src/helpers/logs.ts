/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { LogEntity } from "@/types"

/**
 * Joins the log history of {@link IHttpLogsApiService} with the live lines of {@link IWsLogsApiService} that arrive
 * while the history is loading and right after it. Both cover the same moment, so without it lines could be lost
 * or shown twice.
 * Create a new one for every log view: it remembers the history it has seen.
 */
export class LiveLogsJoiner {
  private waiting: LogEntity[] | null = []
  private historyTail: string[] = []

  /**
   * Accepts a batch of live lines.
   *
   * @param batch - Live lines in order.
   * @returns Lines to show now; empty while the history is loading.
   */
  addLive(batch: LogEntity[]): LogEntity[] {
    if (this.waiting) {
      this.waiting.push(...batch)
      return []
    }

    return this.skipKnown(batch)
  }

  /**
   * Accepts the loaded history.
   *
   * @param history - History lines in order, empty if the history could not be loaded.
   * @returns Live lines received meanwhile that must be shown after the history.
   */
  addHistory(history: LogEntity[]): LogEntity[] {
    const waiting = this.waiting ?? []

    this.waiting = null
    this.historyTail = history.map(log => log.message)

    return waiting.length > 0 ? this.skipKnown(waiting) : []
  }

  /**
   * Drops the beginning of a batch that repeats the end of the history. A batch may cover only a part of that end,
   * the rest is then expected in the next batch.
   *
   * @param batch - Live lines in order.
   * @returns Lines that are not in the history.
   */
  private skipKnown(batch: LogEntity[]): LogEntity[] {
    const tail = this.historyTail

    for (let start = 0; start < tail.length; start++) {
      const count = Math.min(tail.length - start, batch.length)
      let matched = 0

      while (matched < count && tail[start + matched] === batch[matched]!.message) matched++

      if (matched === count) {
        this.historyTail = tail.slice(start + count)
        return batch.slice(count)
      }
    }

    this.historyTail = []
    return batch
  }
}
