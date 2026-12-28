/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { useI18n } from "vue-i18n"
import { nextTick, onUnmounted, shallowRef } from "vue"
import type { Ref } from "vue"
import { useNotification } from "@kyvg/vue3-notification"

import { LiveLogsJoiner, getErrorMessage } from "@/helpers"
import type { LogEntity } from "@/types"

import type TabsBlock from "@/components/ui/tabs/TabsBlock.vue"

// Tracebacks and other long messages are written as indented lines after the first one.
const CONTINUATION_REGEX = /^\s/
const NEAR_BOTTOM_PIXELS = 300

/**
 * Parts every log line has. A line without a date belongs to the entry before it.
 */
interface LogParts {
  date: string | null
  message: string
}

/**
 * Log entry on the screen: the parts of its first line, an own ID and the text split into lines.
 */
type LogEntry<Parts extends LogParts> = Omit<Parts, "message"> & {
  id: number
  lines: string[]
}

/**
 * What {@link useLiveLogs} has to know about its component.
 */
interface LiveLogsOptions<Parts extends LogParts> {
  /** Tabs with the entries, one of their panels scrolls. */
  tabsRef: Ref<InstanceType<typeof TabsBlock> | null>
  /** Gets the position of the opened tab. */
  getActiveTabIndex: () => number
  /** Gets how many entries, and lines of one entry, are kept. */
  getMaxLogs: () => number
  /** Splits a raw line into its parts. */
  parseLog: (message: string) => Parts
  /** Loads the history, lines from old to new. */
  loadHistory: () => Promise<LogEntity[]>
}

/**
 * Log view with a history and live lines. The panel follows the newest lines while the user is at the end.
 *
 * @param options - See {@link LiveLogsOptions}.
 * @returns Entries and functions to load the history and to add live lines.
 */
export function useLiveLogs<Parts extends LogParts>(options: LiveLogsOptions<Parts>) {
  const { tabsRef, getActiveTabIndex, getMaxLogs, parseLog, loadHistory } = options

  const { notify } = useNotification()
  const { t } = useI18n()

  // Shallow: Vue would otherwise watch every line of every entry.
  const parsedLogs = shallowRef<LogEntry<Parts>[]>([])

  let nextLogId = 0
  let liveLogsJoiner = new LiveLogsJoiner()

  /**
   * Finds the element that scrolls in the opened tab. It belongs to {@link TabsBlock}, so there is no ref for it.
   *
   * @returns The element, or `null` before the block is on the page.
   */
  function getScrollContainer(): HTMLElement | null {
    const element = tabsRef.value?.$el as HTMLElement | undefined
    if (!element) return null

    return element.querySelectorAll<HTMLElement>(".wrapper")[getActiveTabIndex()] ?? null
  }

  /**
   * Checks whether the user reads the newest lines. Only then new lines may move the panel.
   *
   * @returns `true` near the end, also when there is nothing to scroll.
   */
  function isNearBottom(): boolean {
    const element = getScrollContainer()
    if (!element) return true

    const { scrollTop, scrollHeight, clientHeight } = element
    return scrollHeight - scrollTop - clientHeight <= NEAR_BOTTOM_PIXELS
  }

  /**
   * Shows the newest lines. It waits for the next update of the page, before it the new lines have no height.
   */
  async function scrollToBottom(): Promise<void> {
    await nextTick()

    const element = getScrollContainer()
    if (element) {
      element.scrollTop = element.scrollHeight
    }
  }

  /**
   * Creates an entry with an own ID. The ID is the key in the list, so an entry keeps its element
   * while older ones are removed.
   *
   * @param parts - Parts of the first line.
   * @returns Entry with its text split into lines.
   */
  function createEntry(parts: Parts): LogEntry<Parts> {
    const { message, ...rest } = parts

    return {
      ...rest,
      id: nextLogId++,
      lines: message.split("\n")
    }
  }

  /**
   * Adds a continuation, such as a line of a traceback, to the entry before it. Without one it becomes an own entry.
   * Long entries are cut later by {@link appendLogs}, once for the whole batch.
   *
   * @param target - Entries, changed in place.
   * @param text - Text to add.
   * @param merged - Collects the entries that grew.
   */
  function mergeIntoLast(target: LogEntry<Parts>[], text: string, merged: Set<LogEntry<Parts>>): void {
    const last = target[target.length - 1]

    if (!last) {
      target.push(createEntry(parseLog(text)))
      return
    }

    for (const line of text.split("\n")) {
      last.lines.push(line)
    }

    merged.add(last)
  }

  /**
   * Turns raw lines into entries. A line without a date, or with a space after it, continues the entry before it.
   * Entries that grew over the limit lose their oldest lines.
   *
   * @param target - Entries, changed in place.
   * @param rawLogs - Lines from old to new.
   */
  function appendLogs(target: LogEntry<Parts>[], rawLogs: LogEntity[]): void {
    const merged = new Set<LogEntry<Parts>>()

    for (const log of rawLogs) {
      const parsed = parseLog(log.message)

      if (parsed.date === null) {
        mergeIntoLast(target, log.message, merged)
      } else if (!parsed.message.trim()) {
        continue
      } else if (CONTINUATION_REGEX.test(parsed.message)) {
        mergeIntoLast(target, parsed.message, merged)
      } else {
        target.push(createEntry(parsed))
      }
    }

    const maxLogs = getMaxLogs()

    for (const entry of merged) {
      if (entry.lines.length > maxLogs) {
        entry.lines.splice(0, entry.lines.length - maxLogs)
      }
    }
  }

  /**
   * Shows entries, at most as many as the limit allows.
   *
   * @param logs - Entries from old to new.
   */
  function setLogs(logs: LogEntry<Parts>[]): void {
    const maxLogs = getMaxLogs()

    parsedLogs.value = logs.length > maxLogs ? logs.slice(-maxLogs) : logs
  }

  /**
   * Loads the history and adds the live lines that came meanwhile, see {@link LiveLogsJoiner}. If the history cannot
   * be loaded, the live lines are added to the shown entries. Call it again after a reconnect: the lines sent while
   * there was no connection are lost.
   */
  async function fetchHistory(): Promise<void> {
    const joiner = new LiveLogsJoiner()
    liveLogsJoiner = joiner

    try {
      const history = await loadHistory()

      // A later call has replaced this one.
      if (liveLogsJoiner !== joiner) return

      const wasNearBottom = isNearBottom()
      const logs: LogEntry<Parts>[] = []

      appendLogs(logs, [...history, ...joiner.addHistory(history)])
      setLogs(logs)

      if (wasNearBottom) {
        await scrollToBottom()
      }
    } catch (error: unknown) {
      if (liveLogsJoiner !== joiner) return

      await showLiveLogs(joiner.addHistory([]))

      notify({
        type: "error",
        text: getErrorMessage(error, t("logs.fetch.error"))
      })
    }
  }

  /**
   * Shows new lines. While the history is loading they wait in {@link LiveLogsJoiner}.
   *
   * @param batch - Lines from old to new.
   */
  async function addLiveLogs(batch: LogEntity[]): Promise<void> {
    await showLiveLogs(liveLogsJoiner.addLive(batch))
  }

  /**
   * Adds live lines to the entries. The list is copied, so the page is updated once per batch and not once per line.
   * The panel moves only if the user was at the end.
   *
   * @param liveLogs - Lines from old to new.
   */
  async function showLiveLogs(liveLogs: LogEntity[]): Promise<void> {
    if (liveLogs.length === 0) return

    const wasNearBottom = isNearBottom()
    const logs = parsedLogs.value.slice()

    appendLogs(logs, liveLogs)
    setLogs(logs)

    if (wasNearBottom) {
      await scrollToBottom()
    }
  }

  // An answer that comes after the page was left is not needed any more.
  onUnmounted(() => {
    liveLogsJoiner = new LiveLogsJoiner()
  })

  return { parsedLogs, fetchHistory, addLiveLogs, scrollToBottom }
}
