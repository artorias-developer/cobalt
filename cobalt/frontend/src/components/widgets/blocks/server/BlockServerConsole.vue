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
      v-if="!hasLogsViewAccess"
      :icon="padlockIcon"
      :text="$t('common.accessDenied')"
    />
    <Message
      v-else-if="parsedLogs.length === 0"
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
          <div v-for="log in parsedLogs" :key="log.id" class="item">
            <template v-for="(line, lineIndex) in log.lines" :key="lineIndex">
              <div class="line">
                <span class="message">
                  <template v-if="lineIndex === 0">
                    <span v-if="log.date" class="date">{{ log.date }}</span>
                    >
                  </template>{{ line }}
                </span>
              </div>
            </template>
          </div>
        </div>
      </template>
    </TabsBlock>
    <template v-if="hasConsoleExecuteAccess">
      <div class="console-input-wrapper">
        <input
          class="console-input"
          v-model="command"
          :placeholder="$t('logs.placeholder')"
          name="server-console"
          @keydown.enter="handleExecute"
          @keydown.up.prevent="handleHistoryUp"
          @keydown.down.prevent="handleHistoryDown"
        />
        <div class="history-arrows">
          <button type="button" class="arrow-btn" @click="handleHistoryUp" v-html="angleUpIcon" />
          <button type="button" class="arrow-btn" @click="handleHistoryDown" v-html="angleDownIcon" />
        </div>
      </div>
    </template>
  </Block>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { inject, onMounted, onUnmounted, ref, shallowRef, computed, nextTick, watch } from "vue"
import { useNotification } from "@kyvg/vue3-notification"

import { useServerConsoleStore, useUserStore } from "@/stores"
import {
  LOCALE_HELPER_KEY,
  HTTP_LOGS_API_SERVICE_KEY,
  HTTP_SERVERS_API_SERVICE_KEY,
  WS_LOGS_API_SERVICE_KEY
} from "@/constants"
import { LiveLogsJoiner, getErrorMessage } from "@/helpers"
import { PermissionEnum } from "@/types"
import type { LogEntity, WsServerMessageEntity } from "@/types"

import Block from "@/components/ui/Block.vue"
import Header from "@/components/ui/Header.vue"
import TabsBlock from "@/components/ui/tabs/TabsBlock.vue"
import Message from "@/components/ui/Message.vue"

import monitorIcon from "@/assets/images/svg/monitor.svg?raw"
import padlockIcon from "@/assets/images/svg/padlock.svg?raw"
import listIcon from "@/assets/images/svg/clipboard-blank.svg?raw"
import angleUpIcon from "@/assets/images/svg/angle-up.svg?raw"
import angleDownIcon from "@/assets/images/svg/angle-down.svg?raw"

/**
 * Parts of one console line. Games write levels in too many ways, so unlike {@link ParsedLogParts} there is none.
 */
interface ServerLogParts {
  date: string | null
  message: string
}

/**
 * Console entry on the screen. Lines without an own date belong to the entry before them.
 */
interface ServerLog {
  id: number
  date: string | null
  lines: string[]
}

const props = defineProps<{
  serverId: number
  title?: string
  description?: string
  maxLogs: number
}>()

const wsLogsApiService = inject(WS_LOGS_API_SERVICE_KEY)!
const httpLogsApiService = inject(HTTP_LOGS_API_SERVICE_KEY)!
const httpServersApiService = inject(HTTP_SERVERS_API_SERVICE_KEY)!
const localeHelper = inject(LOCALE_HELPER_KEY)!
const userStore = useUserStore()
const serverConsoleStore = useServerConsoleStore()
const { notify } = useNotification()
const { t } = useI18n()

const TAB_VALUE = "logs"

// Shallow: Vue would otherwise watch every line of every entry.
const parsedLogs = shallowRef<ServerLog[]>([])
const tabsRef = ref<InstanceType<typeof TabsBlock> | null>(null)
const activeTab = ref<string | null>(TAB_VALUE)
const command = ref("")

const LOG_REGEX = /^(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2}:\d{2})(?:\.\d+)?Z? ?(.*)/s
// Stack traces of the games are indented lines after the message.
const CONTINUATION_REGEX = /^\s/

let nextLogId = 0
const liveLogsJoiner = new LiveLogsJoiner()

/**
 * Splits a console line into the date Docker put in front of it and the text of the game. The time is shown
 * in the timezone of the user.
 *
 * @param message - Line, for example `2026-04-06T15:48:37.123Z Done`.
 * @returns Parts of the line, without a date if it does not start with one.
 */
function parseLog(message: string): ServerLogParts {
  const match = message.match(LOG_REGEX)

  if (match) {
    const date = `${match[1]} ${match[2]}Z`
    const time = localeHelper.formatTimeWithSeconds(date)

    return {
      date: `${match[1]} ${time}`,
      message: match[3] ?? ""
    }
  }

  return {
    date: null,
    message: message
  }
}

/**
 * Finds the element that scrolls. It belongs to {@link TabsBlock}, so there is no ref for it.
 *
 * @returns The element, or `null` before the block is on the page.
 */
function getScrollContainer(): HTMLElement | null {
  const element = tabsRef.value?.$el as HTMLElement | undefined
  if (!element) return null

  const wrappers = Array.from(element.querySelectorAll('.wrapper')) as HTMLElement[]

  return wrappers[0] ?? null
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
function createEntry(parts: ServerLogParts): ServerLog {
  return {
    id: nextLogId++,
    date: parts.date,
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
function mergeIntoLast(target: ServerLog[], text: string, merged: Set<ServerLog>): void {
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
 * Entries that grew over `maxLogs` lines lose their oldest lines.
 *
 * @param target - Entries, changed in place.
 * @param rawLogs - Lines from old to new.
 */
function appendLogs(target: ServerLog[], rawLogs: LogEntity[]): void {
  const merged = new Set<ServerLog>()

  for (const log of rawLogs) {
    const parsed = parseLog(log.message)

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
    const raw = await httpLogsApiService.getServerAll(props.serverId)

    const result: ServerLog[] = []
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
 * Shows new console lines. The messages of all subscribed servers come here, others are skipped.
 * While the history is loading they wait in {@link LiveLogsJoiner}.
 *
 * @param message - Message with the lines.
 */
async function handleLogUpdate(message: WsServerMessageEntity<LogEntity[]>): Promise<void> {
  if (message.server_id !== props.serverId) return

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
 * Sends the typed command to the game. On success it goes into the history of {@link useServerConsoleStore},
 * otherwise it stays in the field. The answer of the game comes as a log line.
 */
async function handleExecute(): Promise<void> {
  if (!command.value.trim()) return

  try {
    await httpServersApiService.execute(props.serverId, {
      command: command.value
    })

    serverConsoleStore.push(props.serverId, command.value)
    serverConsoleStore.resetNavigation(props.serverId)
    command.value = ""
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("logs.execute.error"))
    })
  }
}

/**
 * Shows the previous command, see {@link useServerConsoleStore.navigateUp}.
 */
function handleHistoryUp(): void {
  const value = serverConsoleStore.navigateUp(props.serverId, command.value)
  if (value !== null) command.value = value
}

/**
 * Shows the next command, see {@link useServerConsoleStore.navigateDown}.
 */
function handleHistoryDown(): void {
  const value = serverConsoleStore.navigateDown(props.serverId)
  if (value !== null) command.value = value
}

/**
 * Builds the only tab, its name has the number of entries.
 *
 * @returns One tab.
 */
const logTabs = computed(() => [
  {
    label: `${t("logs.title")} ${parsedLogs.value.length}`,
    value: TAB_VALUE
  }
])

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_LOGS_VIEW}.
 */
const hasLogsViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_LOGS_VIEW)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_CONSOLE_EXECUTE}.
 */
const hasConsoleExecuteAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_CONSOLE_EXECUTE)
)

watch(activeTab, async () => {
  await scrollToBottom()
})

onMounted(() => {
  if (hasLogsViewAccess.value) {
    fetchInitialData()
    wsLogsApiService.subscribeServer(props.serverId, handleLogUpdate)
  }
})

onUnmounted(() => {
  wsLogsApiService.unsubscribeServer(props.serverId, handleLogUpdate)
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

  .console-input-wrapper {
    display: flex;
    position: relative;

    .console-input {
      width: 100%;
      background-color: var(--color-block-alt);
      padding: $space-xl;
      border-radius: 0 0 12px 12px;
      border: none;
      color: var(--color-description);
      font-size: $font-md;
      font-weight: 600;
      font-family: "Montserrat", sans-serif;
      box-sizing: border-box;
      outline: none;

      &::placeholder {
        opacity: 1;
        color: var(--color-description);
      }
    }

    .history-arrows {
      height: 100%;
      display: flex;
      flex-direction: column;
      justify-content: center;
      gap: $space-md;
      position: absolute;
      right: $space-xl;
      bottom: 0;

      .arrow-btn {
        width: 11px;
        height: 11px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: var(--color-description);
        background-color: transparent;
        border: none;
        padding: 0;
        cursor: pointer;
        transition: color 0.3s;

        &:hover {
          color: var(--color-title);
        }

        svg {
          width: 100%;
          height: 100%;
          object-fit: contain;
        }
      }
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

    .console-input-wrapper {
      .console-input {
        font-size: $font-sm;
        padding: $space-lg;
      }

      .history-arrows {
        right: $space-lg;

        .arrow-btn {
          width: 9px;
          height: 9px;
        }
      }
    }
  }
}
</style>