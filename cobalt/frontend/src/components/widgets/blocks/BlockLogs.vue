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
        <div class="items">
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

const parsedLogs = shallowRef<ParsedLog[]>([])
const tabsRef = ref<InstanceType<typeof TabsBlock> | null>(null)
const activeTab = ref<string | null>(null)

const LOG_REGEX = /^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2})\s+(INFO|ERROR|WARNING|WARN|DEBUG|CRITICAL)? (.*)/s
const CONTINUATION_REGEX = /^\s/

let nextLogId = 0
const LEVEL_ORDER: Record<string, number> = {
  Info: 0,
  Warn: 1,
  Error: 2,
  Critical: 3,
  Debug: 4
}
const LEVEL_ALIAS: Record<string, string> = {
  INF: "Info",
  WRN: "Warn",
  ERR: "Error",
  EXC: "Critical"
}

/**
 * Guesses log level from message content.
 *
 * Parameters:
 * - message: Log message string.
 *
 * Returns:
 * - string: Guessed log level.
 */
function guessLevel(message: string): string {
  if (/warn(ing)?/i.test(message)) return "Warn"
  if (/error|exception|failed|failure/i.test(message)) return "Error"
  return "Info"
}

/**
 * Parses a raw log message into a structured ParsedLog object.
 * Supports format: "2026-04-06 15:48:37 LEVEL message"
 *
 * Parameters:
 * - message: Raw log string to parse.
 * - regex: Regular expression to match against.
 *
 * Returns:
 * - ParsedLogParts: Object with nullable date, level, and message body.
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
 * Returns the active scrollable panel container.
 *
 * Parameters:
 * - null.
 *
 * Returns:
 * - HTMLElement | null: The active `.wrapper` element, or null if not found.
 */
function getScrollContainer(): HTMLElement | null {
  const element = tabsRef.value?.$el as HTMLElement | undefined
  if (!element) return null

  const wrappers = Array.from(element.querySelectorAll('.wrapper')) as HTMLElement[]
  const index = logTabs.value.findIndex(tab => tab.value === activeTab.value)

  return wrappers[index] ?? null
}

/**
 * Checks if the user is near the bottom of the log panel.
 *
 * Parameters:
 * - null.
 *
 * Returns:
 * - boolean: `true` if user is near the bottom.
 */
function isNearBottom(): boolean {
  const element = getScrollContainer()
  if (!element) return true
  const { scrollTop, scrollHeight, clientHeight } = element
  return scrollHeight - scrollTop - clientHeight <= 300
}

/**
 * Scrolls the active log panel to the bottom after the next DOM update.
 *
 * Parameters:
 * - null.
 *
 * Returns:
 * - Promise<void>.
 */
async function scrollToBottom(): Promise<void> {
  await nextTick()
  const el = getScrollContainer()
  if (el) {
    el.scrollTop = el.scrollHeight
  }
}

/**
 * Creates a log entry with a unique ID from parsed log parts.
 *
 * Parameters:
 * - parts: Parsed date, level and message.
 *
 * Returns:
 * - ParsedLog: Log entry whose message is split into lines.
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
 * Appends a continuation text to the lines of the last entry of the target array.
 * If the target is empty, parses the text as a new entry.
 * Lines are appended in place; trimming to maxLogs is done once per batch by appendLogs.
 *
 * Parameters:
 * - target: ParsedLog array to merge into.
 * - text: Text to append to the last entry.
 * - merged: Entries changed by the current batch.
 *
 * Returns:
 * - void.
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
 * Appends a batch of raw log objects into the target ParsedLog array and trims every entry
 * that grew past maxLogs lines.
 *
 * Parameters:
 * - target: Target ParsedLog array to append into.
 * - rawLogs: Raw log objects with a message field.
 *
 * Returns:
 * - void.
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
 * Fetches initial logs from the API and populates parsedLogs.
 *
 * Parameters:
 * - null.
 *
 * Returns:
 * - Promise<void>.
 */
async function fetchInitialData(): Promise<void> {
  try {
    const raw = await httpLogsApiService.getHostAll()

    const result: ParsedLog[] = []
    appendLogs(result, raw)
    parsedLogs.value = result.length > props.maxLogs ? result.slice(-props.maxLogs) : result

    await scrollToBottom()
  } catch (error: any) {
    notify({
      type: "error",
      text: error?.response?.data?.message ?? t("logs.fetch.error")
    })
  }
}

/**
 * Handles real-time log updates received from WebSocket.
 * Appends the batch to a copy of the list (one reactive update per batch), trims it to maxLogs
 * and keeps the panel at the bottom if the user was there before the batch arrived.
 *
 * Parameters:
 * - message: Message object containing log data.
 *
 * Returns:
 * - Promise<void>.
 */
async function handleLogUpdate(message: WsMessageEntity<LogEntity[]>): Promise<void> {
  const wasNearBottom = isNearBottom()
  const logs = parsedLogs.value.slice()

  appendLogs(logs, message.data)
  parsedLogs.value = logs.length > props.maxLogs ? logs.slice(-props.maxLogs) : logs

  if (wasNearBottom) {
    await scrollToBottom()
  }
}

/**
 * Builds the list of tabs from existing log levels.
 * Does not include an "All" tab - first available level is selected by default.
 *
 * Parameters:
 * - null.
 *
 * Returns:
 * - Array<{ label: string, value: string }>: Tab definitions for each log level.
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
 * Returns logs filtered by the active tab level.
 *
 * Parameters:
 * - null.
 *
 * Returns:
 * - ParsedLog[]: Filtered log entries matching the active level.
 */
const filteredLogs = computed(() => {
  if (!activeTab.value) return parsedLogs.value
  return parsedLogs.value.filter(log => (log.level ?? "Info") === activeTab.value)
})

/**
 * Checks whether the current user has access to view host logs.
 *
 * Parameters:
 * - null.
 *
 * Returns:
 * - boolean: `true` if the user has the required permission, `false` otherwise.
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