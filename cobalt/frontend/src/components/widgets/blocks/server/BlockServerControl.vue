<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <Block class="info" padded gapped>
    <Header
      :icon="listIcon"
      icon-color="blue"
      :title="$t('servers.server.overview.control.title')"
      :description="$t('servers.server.overview.control.description')"
      :icon-filled="true"
    />
    <Message
      v-if="fields.length === 0"
      :icon="listBlankIcon"
      :text="$t('common.noData')"
    />
    <div v-else class="fields">
      <div v-for="field in fields" :key="field.label" class="field">
        <span class="label">{{ field.label }}</span>
        <span
          class="value"
          :class="{ copyable: field.copyable }"
          @click="field.copyable && copyValue(field.value)"
        >
          {{ field.value ?? $t('common.unknown') }}
        </span>
      </div>
    </div>
    <div v-if="hasAnyVisibleButton" class="actions">
      <ButtonGhost
        v-if="!status?.running && hasServerStartAccess"
        :icon="startIcon"
        :text="$t('servers.server.overview.control.start.label')"
        base-color="green"
        hover-color="green"
        :filled="true"
        align="center"
        name="server-start"
        :disabled="isServerBusy"
        :is-loading="isServerStarting"
        @click="handleServerStart"
      />
      <ButtonGhost
        v-if="status?.running && hasServerStopAccess"
        :icon="stopIcon"
        :text="$t('servers.server.overview.control.stop.label')"
        base-color="red"
        hover-color="red"
        :filled="true"
        align="center"
        name="server-stop"
        :disabled="isServerBusy"
        :is-loading="isServerStoping"
        @click="handleServerStop"
      />
      <ButtonGhost
        v-if="hasServerStartAccess"
        :icon="restartIcon"
        :text="$t('servers.server.overview.control.restart.label')"
        base-color="gray"
        hover-color="gray"
        :filled="true"
        align="center"
        name="server-restart"
        :disabled="isServerBusy"
        :is-loading="isServerRestarting"
        @click="handleServerRestart"
      />
    </div>
    <slot/>
  </Block>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { computed, ref, inject } from "vue"
import { useNotification } from "@kyvg/vue3-notification"

import { useUserStore, useServerStore } from "@/stores"
import { HTTP_SERVERS_API_SERVICE_KEY } from "@/constants"
import { PermissionEnum, ServerStateEnum } from "@/types"
import type { InfoField } from "@/types"
import { getErrorMessage } from "@/helpers"

import Block from "@/components/ui/Block.vue"
import Header from "@/components/ui/Header.vue"
import Message from "@/components/ui/Message.vue"
import ButtonGhost from "@/components/ui/buttons/ButtonGhost.vue"

import listIcon from "@/assets/images/svg/list.svg?raw"
import listBlankIcon from "@/assets/images/svg/clipboard-blank.svg?raw"
import startIcon from "@/assets/images/svg/play.svg?raw"
import stopIcon from "@/assets/images/svg/stop.svg?raw"
import restartIcon from "@/assets/images/svg/restart.svg?raw"

const props = defineProps<{
  serverId: number
}>()

const httpServersApiService = inject(HTTP_SERVERS_API_SERVICE_KEY)!
const serverStore = useServerStore()
const userStore = useUserStore()
const { notify } = useNotification()
const { t } = useI18n()

const isServerStarting = ref<boolean>(false)
const isServerStoping = ref<boolean>(false)
const isServerRestarting = ref<boolean>(false)

/**
 * Loads the container status into {@link useServerStore}. An error is shown here and not thrown.
 */
async function fetchServerStatus(): Promise<void> {
  try {
    const data = await httpServersApiService.status(props.serverId)
    serverStore.setStatus(props.serverId, data)
    // The game servers run on the same host as the dashboard.
    serverStore.setHostname(props.serverId, window.location.hostname)
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.overview.control.fetch.error"))
    })
  }
}

/**
 * Starts the server. The status is loaded again also after an error, so the buttons show the real state.
 */
async function handleServerStart(): Promise<void> {
  if (isServerBusy.value) return

  isServerStarting.value = true

  try {
    await httpServersApiService.start(props.serverId)
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.overview.control.start.error"))
    })
  }

  try {
    await fetchServerStatus()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.overview.control.fetch.error"))
    })
  }

  isServerStarting.value = false
}

/**
 * Stops the server. The status is loaded again also after an error, so the buttons show the real state.
 */
async function handleServerStop(): Promise<void> {
  if (isServerBusy.value) return

  isServerStoping.value = true

  try {
    await httpServersApiService.stop(props.serverId)
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.overview.control.stop.error"))
    })
  }

  try {
    await fetchServerStatus()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.overview.control.fetch.error"))
    })
  }

  isServerStoping.value = false
}

/**
 * Restarts the server. The status is loaded again also after an error, so the buttons show the real state.
 */
async function handleServerRestart(): Promise<void> {
  if (isServerBusy.value) return

  isServerRestarting.value = true

  try {
    await httpServersApiService.restart(props.serverId)
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.overview.control.restart.error"))
    })
  }

  try {
    await fetchServerStatus()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.overview.control.fetch.error"))
    })
  }

  isServerRestarting.value = false
}

/**
 * Copies a value to the clipboard.
 *
 * @param value - Text; `null` does nothing.
 */
async function copyValue(value: string | null): Promise<void> {
  if (!value) return

  try {
    await navigator.clipboard.writeText(value)
    notify({
      type: "success",
      text: t("common.copy.success")
    })
  } catch {
    notify({
      type: "error",
      text: t("common.copy.error")
    })
  }
}

/**
 * Lists the address and the port players connect to.
 *
 * @returns Lines with a copy button, empty while there is nothing to show.
 */
const fields = computed((): InfoField[] => {
  if (!hostname.value && status.value?.port == null) return []

  return [
    {
      label: t("servers.server.overview.control.ipAddress"),
      value: status.value ? hostname.value : null,
      copyable: true
    },
    {
      label: t("servers.server.overview.control.port"),
      value: status.value?.port != null ? String(status.value.port) : null,
      copyable: true
    }
  ]
})

/**
 * Checks whether the row with the buttons is needed. During an upgrade the server cannot be controlled.
 *
 * @returns `true` if at least one button is visible.
 */
const hasAnyVisibleButton = computed((): boolean => {
  if (isUpgrading.value) return false
  if (!status?.value?.running && hasServerStartAccess.value) return true
  if (status?.value?.running && hasServerStopAccess.value) return true
  if (hasServerStartAccess.value) return true
  return false
})

/**
 * Checks whether an action is running. All buttons are disabled then, two actions at once would fight each other.
 *
 * @returns `true` while the server starts, stops or restarts.
 */
const isServerBusy = computed((): boolean =>
  isServerStarting.value || isServerStoping.value || isServerRestarting.value
)

/**
 * Gets the container status.
 *
 * @returns The status, or `null` until it is loaded.
 */
const status = computed(() =>
  serverStore.getStatus(props.serverId)
)

/**
 * Gets the address players connect to.
 *
 * @returns Host name, or `null` until it is set.
 */
const hostname = computed((): string | null =>
  serverStore.getHostname(props.serverId)
)

/**
 * Checks whether an upgrade is running.
 *
 * @returns `true` in the state {@link ServerStateEnum.UPGRADING}.
 */
const isUpgrading = computed((): boolean =>
  serverStore.getState(props.serverId) === ServerStateEnum.UPGRADING
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_START}.
 */
const hasServerStartAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_START)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_STOP}.
 */
const hasServerStopAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_STOP)
)
</script>

<style scoped lang="scss">
.info {
  .fields {
    display: flex;
    flex-direction: column;
    gap: $space-xl;

    .field {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .label {
        color: var(--color-description);
        font-size: $font-md;
        font-weight: 600;
      }

      .value {
        color: var(--color-title);
        font-size: $font-md;
        font-weight: 600;

        &.copyable {
          cursor: pointer;
        }
      }
    }
  }

  .actions {
    display: flex;
    gap: $space-md;

    :deep(.button) {
      width: 100%;
    }
  }

  .message {
    flex: 1;
    min-height: 50px;
    justify-content: center;
  }
}

@media (max-width: 768px) {
  .info {
    .fields {
      gap: $space-lg;

      .field {
        .label,
        .value {
          font-size: $font-sm;
        }
      }
    }
  }
}

@media (max-width: 320px) {
  .info {
    .actions {
      flex-wrap: wrap;
    }
  }
}
</style>