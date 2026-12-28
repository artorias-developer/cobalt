<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <Block :class="metric" padded gapped>
    <Header
      :icon="icon ?? source.icon"
      :icon-color="iconColor ?? source.color"
      :title="title ?? source.title"
      :description="description ?? source.description"
      :size="size"
      :icon-filled="filled"
    />
    <Message
      v-if="mode !== 'empty' && !hasViewAccess"
      :icon="padlockIcon"
      :text="$t('common.accessDenied')"
    />
    <Message
      v-else-if="mode === 'empty'"
      :icon="listIcon"
      :text="$t('common.noData')"
    />
    <ChartLine
      v-else
      ref="chartRef"
      :color="color ?? source.color"
      :labels-to-show="labelsToShow"
      :max-points="maxPoints"
    />
  </Block>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { ref, computed, watch, onMounted, onUnmounted, inject } from "vue"
import { useNotification } from "@kyvg/vue3-notification"

import { useUserStore } from "@/stores"
import { LOCALE_HELPER_KEY, WS_METRICS_API_SERVICE_KEY, HTTP_METRICS_API_SERVICE_KEY } from "@/constants"
import { PermissionEnum } from "@/types"
import type {
  UniversalBlockMode,
  Color,
  BlockHeaderSize,
  MetricEntity,
  UsageMetric,
  WsMessageEntity,
  WsServerMessageEntity
} from "@/types"
import { getErrorMessage } from "@/helpers"

import Block from "@/components/ui/Block.vue"
import Header from "@/components/ui/Header.vue"
import ChartLine from "@/components/ui/charts/ChartLine.vue"
import Message from "@/components/ui/Message.vue"

import cpuIcon from "@/assets/images/svg/cpu.svg?raw"
import ramIcon from "@/assets/images/svg/ram.svg?raw"
import padlockIcon from "@/assets/images/svg/padlock.svg?raw"
import listIcon from "@/assets/images/svg/clipboard-blank.svg?raw"

const props = withDefaults(defineProps<{
  metric: UsageMetric
  mode: UniversalBlockMode
  serverId?: number
  color?: Color
  icon?: string
  iconColor?: Color
  title?: string
  description?: string
  size?: BlockHeaderSize
  filled?: boolean
  labelsToShow: number
  maxPoints: number
}>(), {
  serverId: undefined,
  color: undefined,
  icon: undefined,
  iconColor: undefined,
  title: undefined,
  description: undefined,
  size: "large",
  filled: true
})

const localeHelper = inject(LOCALE_HELPER_KEY)!
const wsMetricsApiService = inject(WS_METRICS_API_SERVICE_KEY)!
const httpMetricsApiService = inject(HTTP_METRICS_API_SERVICE_KEY)!
const userStore = useUserStore()
const { notify } = useNotification()
const { t } = useI18n()

/**
 * Collects everything that differs between the CPU load and the memory usage, the rest of the component is the same
 * for both.
 *
 * @returns Look, texts, permissions and API calls of the shown metric.
 */
const source = computed(() => ({
  cpu: {
    icon: cpuIcon,
    color: "blue" as Color,
    title: t("metrics.cpu.title"),
    description: t("metrics.cpu.description"),
    fetchError: t("metrics.cpu.fetch.error"),
    hostPermission: PermissionEnum.DASHBOARD_CPU_VIEW,
    serverPermission: PermissionEnum.SERVER_CPU_VIEW,
    getHost: () => httpMetricsApiService.getHostAllCpu(),
    getServer: (serverId: number) => httpMetricsApiService.getServerAllCpu(serverId),
    subscribeHost: () => wsMetricsApiService.subscribeHostCpu(handleMetricUpdate, fetchHistory),
    subscribeServer: (serverId: number) => wsMetricsApiService.subscribeServerCpu(serverId, handleMetricUpdate, fetchHistory),
    unsubscribeHost: () => wsMetricsApiService.unsubscribeHostCpu(handleMetricUpdate, fetchHistory),
    unsubscribeServer: (serverId: number) => wsMetricsApiService.unsubscribeServerCpu(serverId, handleMetricUpdate, fetchHistory)
  },
  ram: {
    icon: ramIcon,
    color: "green" as Color,
    title: t("metrics.ram.title"),
    description: t("metrics.ram.description"),
    fetchError: t("metrics.ram.fetch.error"),
    hostPermission: PermissionEnum.DASHBOARD_RAM_VIEW,
    serverPermission: PermissionEnum.SERVER_RAM_VIEW,
    getHost: () => httpMetricsApiService.getHostAllRam(),
    getServer: (serverId: number) => httpMetricsApiService.getServerAllRam(serverId),
    subscribeHost: () => wsMetricsApiService.subscribeHostRam(handleMetricUpdate, fetchHistory),
    subscribeServer: (serverId: number) => wsMetricsApiService.subscribeServerRam(serverId, handleMetricUpdate, fetchHistory),
    unsubscribeHost: () => wsMetricsApiService.unsubscribeHostRam(handleMetricUpdate, fetchHistory),
    unsubscribeServer: (serverId: number) => wsMetricsApiService.unsubscribeServerRam(serverId, handleMetricUpdate, fetchHistory)
  }
})[props.metric])

const chartRef = ref<InstanceType<typeof ChartLine> | null>(null)

/**
 * Draws an empty {@link ChartLine} with a loading animation and fills it.
 */
async function fetchInitialData(): Promise<void> {
  await chartRef.value?.initChart([])
  chartRef.value?.showLoading()

  await fetchHistory()

  chartRef.value?.hideLoading()
}

/**
 * Loads the history of the metric into the drawn chart. It is also called after a reconnect: the values sent while
 * there was no connection are lost.
 */
async function fetchHistory(): Promise<void> {
  try {
    const data = props.mode === "server"
      ? await source.value.getServer(props.serverId!)
      : await source.value.getHost()

    const points = data.map((item) => ({
      date: localeHelper.formatTime(item.date),
      value: item.value
    }))

    chartRef.value?.setData(points)
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, source.value.fetchError)
    })
  }
}

/**
 * Adds a live value to the chart. The values of all subscribed servers come here, others are skipped.
 *
 * @param metric - Message with the value.
 */
function handleMetricUpdate(metric: WsMessageEntity<MetricEntity> | WsServerMessageEntity<MetricEntity>): void {
  if (props.mode === "server" && "server_id" in metric && metric.server_id !== props.serverId) return

  const formattedDate = localeHelper.formatTime(metric.data.date)
  chartRef.value?.addPoint(formattedDate, metric.data.value)
}

/**
 * Checks the right to see the metric. The host and the servers have different permissions.
 *
 * @returns `true` if the user has the {@link PermissionEnum} value of this metric.
 */
const hasViewAccess = computed((): boolean =>
  props.mode === "server"
    ? userStore.hasPermission(source.value.serverPermission)
    : userStore.hasPermission(source.value.hostPermission)
)

let isSubscribed = false

/**
 * Loads the history and starts receiving live values.
 */
function show(): void {
  if (isSubscribed) return
  isSubscribed = true

  fetchInitialData()

  if (props.mode === "server") {
    source.value.subscribeServer(props.serverId!)
  } else {
    source.value.subscribeHost()
  }
}

/**
 * Stops receiving live values. The chart stays as it is.
 */
function hide(): void {
  if (!isSubscribed) return
  isSubscribed = false

  if (props.mode === "server") {
    source.value.unsubscribeServer(props.serverId!)
  } else {
    source.value.unsubscribeHost()
  }
}

/**
 * Checks whether there is something to show. The `empty` mode is a placeholder without data.
 *
 * @returns `true` to load the data.
 */
const canView = computed((): boolean =>
  props.mode !== "empty" && hasViewAccess.value
)

watch(
  canView,
  (value) => value ? show() : hide(),
  { flush: "post" }
)

onMounted(() => {
  if (canView.value) show()
})

onUnmounted(hide)
</script>

<style scoped lang="scss">
.cpu,
.ram {
  height: 100%;
  min-height: 220px;
  max-height: 360px;

  .chart,
  .message {
    height: 100%;
  }

  .message {
    justify-content: center;
  }
}
</style>