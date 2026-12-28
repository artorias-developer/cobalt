<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <Block class="logs">
    <div class="heading">
      <Header
        :icon="monitorIcon"
        icon-color="blue"
        :title="title ?? $t('logs.title')"
        :description="description ?? $t('logs.description')"
        :icon-filled="true"
      />
    </div>
    <Message
      v-if="mode !== 'empty' && !hasLogsViewAccess"
      :icon="padlockIcon"
      :text="$t('common.accessDenied')"
    />
    <Message
      v-else-if="mode === 'empty' || parsedLogs.length === 0"
      :icon="listIcon"
      :text="$t('common.noData')"
    />
    <TabsBlock
      v-else
      ref="tabsRef"
      :tabs="logTabs"
      v-model="activeTab"
    >
      <template v-for="tab in logTabs" :key="tab.value" #[tab.value]>
        <!-- The tabs stay on the page while they are hidden, so only the opened one gets the rows. -->
        <div v-if="tab.value === activeTab" class="items">
          <div v-for="log in filteredLogs" :key="log.id" class="item">
            <template v-for="(line, lineIndex) in log.lines" :key="lineIndex">
              <div class="line">
                <span class="message">
                  <template v-if="lineIndex === 0">
                    <span v-if="log.date" class="date">{{ log.date }}</span>
                    <span v-if="log.level" class="level" :class="log.level.toLowerCase()">[{{ log.level }}]</span>
                  </template>{{ line }}
                </span>
              </div>
            </template>
          </div>
        </div>
      </template>
    </TabsBlock>
  </Block>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { inject, onMounted, onUnmounted, ref, shallowRef, computed, nextTick, watch } from "vue"
import { useNotification } from "@kyvg/vue3-notification"

import { useUserStore } from "@/stores"
import {
  LOCALE_HELPER_KEY,
  HTTP_LOGS_API_SERVICE_KEY,
  WS_LOGS_API_SERVICE_KEY
} from "@/constants"
import { LiveLogsJoiner, getErrorMessage } from "@/helpers"
import { PermissionEnum } from "@/types"
import type { BlockMode, ParsedLog, ParsedLogParts, LogEntity, WsMessageEntity } from "@/types"

import Block from "@/components/ui/Block.vue"
import Header from "@/components/ui/Header.vue"
import TabsBlock from "@/components/ui/tabs/TabsBlock.vue"
import Message from "@/components/ui/Message.vue"

import monitorIcon from "@/assets/images/svg/monitor.svg?raw"
import padlockIcon from "@/assets/images/svg/padlock.svg?raw"
import listIcon from "@/assets/images/svg/clipboard-blank.svg?raw"

const props = defineProps<{
  mode: BlockMode
  title?: string
  description?: string
  maxLogs: number
}>()

const wsLogsApiService = inject(WS_LOGS_API_SERVICE_KEY)!
const httpLogsApiService = inject(HTTP_LOGS_API_SERVICE_KEY)!
const localeHelper = inject(LOCALE_HELPER_KEY)!
const userStore = useUserStore()
const { notify } = useNotification()
const { t } = useI18n()

// Shallow: Vue would otherwise watch every line of every entry.
const parsedLogs = shallowRef<ParsedLog[]>([])
const tabsRef = ref<InstanceType<typeof TabsBlock> | null>(null)
const activeTab = ref<string | null>(null)

const LOG_REGEX = /^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2})\s+(INFO|ERROR|WARNING|WARN|DEBUG|CRITICAL)? (.*)/s
// Tracebacks and other long messages are written as indented lines after the first one.
const CONTINUATION_REGEX = /^\s/

let nextLogId = 0
const liveLogsJoiner = new LiveLogsJoiner()
const LEVEL_ORDER: Record<string, number> = {
  Info: 0,
  Warn: 1,
  Error: 2,
  Critical: 3,
  Debug: 4
}
// Short names used by the other containers of the stack.
const LEVEL_ALIAS: Record<string, string> = {
  INF: "Info",
  WRN: "Warn",
  ERR: "Error",
  EXC: "Critical"
}

/**
 * Guesses the level of a line that has none from words such as `error` or `failed`.
 *
 * @param message - Text of the line.
 * @returns `Warn`, `Error` or `Info`.
 */
function guessLevel(message: string): string {
  if (/warn(ing)?/i.test(message)) return "Warn"
  if (/error|exception|failed|failure/i.test(message)) return "Error"
  return "Info"
}

/**
 * Splits a line of the dashboard log into date, level and text. The short level names of the other containers are
 * brought to one form, a missing level is guessed by {@link guessLevel}. The time is shown in the timezone of the user.
 *
 * @param message - Line, for example `2026-04-06 15:48:37 INFO Started`.
 * @param regex - Expression with four groups: date, time, level and text.
 * @returns Parts of the line, without a date if it does not match.
 */
function parseLog(message: string, regex: RegExp): ParsedLogParts {
  const match = message.match(regex)

  if (match) {
    const rawLevel = match[3]
    const rest = match[4] ?? ""
    let level: string

    if (!rawLevel) {
      level = guessLevel(rest)
    } else if (LEVEL_ALIAS[rawLevel.toUpperCase()]) {
      level = LEVEL_ALIAS[rawLevel.toUpperCase()] ?? "Info"
    } else if (rawLevel.toLowerCase() === "warning") {
      level = "Warn"
    } else {
      level = rawLevel.charAt(0).toUpperCase() + rawLevel.slice(1).toLowerCase()
    }

    let date = `${match[1]} ${match[2]}Z`
    let time = localeHelper.formatTimeWithSeconds(date)

    return {
      date: `${match[1]} ${time}`,
      level: level,
      message: rest
    }
  }

  return {
    date: null,
    level: guessLevel(message),
    message: message
  }
}

/**
 * Finds the element that scrolls in the opened tab. It belongs to {@link TabsBlock}, so there is no ref for it.
 *
 * @returns The element, or `null` before the block is on the page.
 */
function getScrollContainer(): HTMLElement | null {
  const element = tabsRef.value?.$el as HTMLElement | undefined
  if (!element) return null

  const wrappers = Array.from(element.querySelectorAll('.wrapper')) as HTMLElement[]
  const index = logTabs.value.findIndex(tab => tab.value === activeTab.value)

  return wrappers[index] ?? null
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
  return scrollHeight - scrollTop - clientHeight <= 300
}

/**
 * Shows the newest lines. It waits for the next update of the page, before it the new lines have no height.
 */
async function scrollToBottom(): Promise<void> {
  await nextTick()
  const el = getScrollContainer()
  if (el) {
    el.scrollTop = el.scrollHeight
  }
}

/**
 * Creates an entry with an own ID. The ID is the key in the list, so an entry keeps its element
 * while older ones are removed.
 *
 * @param parts - Parts from {@link parseLog}.
 * @returns Entry with its text split into lines.
 */
function createEntry(parts: ParsedLogParts): ParsedLog {
  return {
    id: nextLogId++,
    date: parts.date,
    level: parts.level,
    lines: parts.message.split("\n")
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
function mergeIntoLast(target: ParsedLog[], text: string, merged: Set<ParsedLog>): void {
  const last = target[target.length - 1]

  if (!last) {
    target.push(createEntry(parseLog(text, LOG_REGEX)))
    return
  }

  for (const line of text.split("\n")) {
    last.lines.push(line)
  }

  merged.add(last)
}

/**
 * Turns raw lines into entries. A line without a date, or with a space after it, continues the entry before it.
 * Entries that grew over `maxLogs` lines lose their oldest lines.
 *
 * @param target - Entries, changed in place.
 * @param rawLogs - Lines from old to new.
 */
function appendLogs(target: ParsedLog[], rawLogs: LogEntity[]): void {
  const merged = new Set<ParsedLog>()

  for (const log of rawLogs) {
    const parsed = parseLog(log.message, LOG_REGEX)

    if (parsed.date !== null) {
      if (!parsed.message.trim()) {
        continue
      }

      if (CONTINUATION_REGEX.test(parsed.message)) {
        mergeIntoLast(target, parsed.message, merged)
      } else {
        target.push(createEntry(parsed))
      }
    } else {
      mergeIntoLast(target, log.message, merged)
    }
  }

  for (const entry of merged) {
    if (entry.lines.length > props.maxLogs) {
      entry.lines.splice(0, entry.lines.length - props.maxLogs)
    }
  }
}

/**
 * Loads the history and adds the live lines that came meanwhile, see {@link LiveLogsJoiner}. If the history cannot
 * be loaded, the live lines are shown without it.
 */
async function fetchInitialData(): Promise<void> {
  try {
    const raw = await httpLogsApiService.getHostAll()

    const result: ParsedLog[] = []
    appendLogs(result, [...raw, ...liveLogsJoiner.addHistory(raw)])
    parsedLogs.value = result.length > props.maxLogs ? result.slice(-props.maxLogs) : result

    await scrollToBottom()
  } catch (error: unknown) {
    await showLiveLogs(liveLogsJoiner.addHistory([]))

    notify({
      type: "error",
      text: getErrorMessage(error, t("logs.fetch.error"))
    })
  }
}

/**
 * Shows new log lines.
 * While the history is loading they wait in {@link LiveLogsJoiner}.
 *
 * @param message - Message with the lines.
 */
async function handleLogUpdate(message: WsMessageEntity<LogEntity[]>): Promise<void> {
  await showLiveLogs(liveLogsJoiner.addLive(message.data))
}

/**
 * Adds live lines and keeps at most `maxLogs` entries. The list is copied, so the page is updated once per batch
 * and not once per line. The panel moves only if the user was at the end.
 *
 * @param liveLogs - Lines from old to new.
 */
async function showLiveLogs(liveLogs: LogEntity[]): Promise<void> {
  if (liveLogs.length === 0) return

  const wasNearBottom = isNearBottom()
  const logs = parsedLogs.value.slice()

  appendLogs(logs, liveLogs)
  parsedLogs.value = logs.length > props.maxLogs ? logs.slice(-props.maxLogs) : logs

  if (wasNearBottom) {
    await scrollToBottom()
  }
}

/**
 * Builds a tab with a counter for every level there are lines of, the most common levels first.
 *
 * @returns Tabs, empty without lines.
 */
const logTabs = computed(() => {
  const counts: Record<string, number> = {}

  for (const log of parsedLogs.value) {
    const level = log.level ?? "Info"
    counts[level] = (counts[level] ?? 0) + 1
  }

  return Object.entries(counts)
    .sort(([a], [b]) => (LEVEL_ORDER[a] ?? 99) - (LEVEL_ORDER[b] ?? 99))
    .map(([level, count]) => ({
      label: `${t(`logs.levels.${level.toLowerCase()}`)} ${count}`,
      value: level
    }))
})

/**
 * Gets the entries of the opened tab.
 *
 * @returns Entries of one level, all of them before a tab is opened.
 */
const filteredLogs = computed(() => {
  if (!activeTab.value) return parsedLogs.value
  return parsedLogs.value.filter(log => (log.level ?? "Info") === activeTab.value)
})

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.DASHBOARD_LOGS_VIEW}.
 */
const hasLogsViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.DASHBOARD_LOGS_VIEW)
)

watch(activeTab, async () => {
  await scrollToBottom()
})

watch(logTabs, (tabs) => {
  const [first] = tabs
  if (!activeTab.value && first) {
    activeTab.value = first.value
  }
})

onMounted(() => {
  if (props.mode !== "empty" && hasLogsViewAccess.value) {
    fetchInitialData()
    wsLogsApiService.subscribeHost(handleLogUpdate)
  }
})

onUnmounted(() => {
  wsLogsApiService.unsubscribeHost(handleLogUpdate)
})
</script>

<style scoped lang="scss">
.logs {
  min-height: 500px;
  display: flex;
  flex-direction: column;

  .heading {
    padding: $space-xl;
  }

  .tabs {
    :deep(.content) {
      padding: $space-xl;
    }
  }

  .items {
    outline: none;

    .item {
      span {
        font-family: "JetBrains Mono", monospace;
        font-weight: 600;
      }

      .line {
        .message {
          color: var(--color-description);
          font-size: $font-sm;
          word-break: break-word;
          line-height: 1.8;
          white-space: pre-wrap;

          .date {
            color: var(--color-title);
            white-space: nowrap;
            flex-shrink: 0;
            margin-right: $space-sm;
          }

          .level {
            font-weight: 700;
            white-space: nowrap;
            flex-shrink: 0;
            margin-right: $space-sm;

            &.info {
              color: var(--color-blue);
            }

            &.error,
            &.critical,
            &.fatal {
              color: var(--color-red);
            }

            &.warn {
              color: var(--color-yellow);
            }

            &.debug {
              color: var(--color-green);
            }
          }
        }
      }
    }
  }

  .message {
    height: 100%;
    justify-content: center;
  }
}

@media (max-width: 768px) {
  .logs {
    .heading {
      padding: $space-lg;
    }

    .tabs {
      :deep(.content) {
        padding: $space-lg;
      }
    }
  }
}
</style>