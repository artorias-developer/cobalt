<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <Block v-if="hasServerUpgradeAccess" class="upgrade" padded gapped>
    <Header
      :icon="updateIcon"
      icon-color="blue"
      :title="$t('servers.server.settings.blocks.upgrade.title')"
      :description="$t('servers.server.settings.blocks.upgrade.description')"
      :icon-filled="true"
    />
    <Message
      v-if="isUpgrading"
      :icon="listIcon"
      :text="$t('servers.server.settings.blocks.upgrade.inProgress')"
    />
    <Message
      v-else-if="gameVersions.length === 0"
      :icon="listIcon"
      :text="$t('servers.server.settings.blocks.upgrade.upToDate')"
    />
    <Form
      v-else
      id="server-upgrade-form"
      ref="serverUpgradeForm"
      class="form"
      :on-submit="() => serverUpgradeForm?.validate() && handleUpgrade()"
    >
      <FormSelect
        v-model="selectedVersion"
        :options="gameVersions"
        :validationName="$t('servers.server.settings.blocks.upgrade.version.label')"
        :label="$t('servers.server.settings.blocks.upgrade.version.label')"
        :placeholder="$t('servers.server.settings.blocks.upgrade.version.placeholder')"
        name="new-server-version"
        :required="true"
      />
      <ButtonSolid
        submit
        form="server-upgrade-form"
        :text="$t('common.upgrade')"
        color="blue"
        name="server-upgrade"
        :is-loading="isServerUpgrading"
      />
    </Form>
  </Block>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { computed, inject, ref } from "vue"
import { useNotification } from "@kyvg/vue3-notification"

import { useUserStore, useServerStore } from "@/stores"
import { HTTP_SERVERS_API_SERVICE_KEY } from "@/constants"
import { PermissionEnum, ServerStateEnum } from "@/types"
import type { SelectOption } from "@/types"
import { getErrorMessage } from "@/helpers"

import Block from "@/components/ui/Block.vue"
import Header from "@/components/ui/Header.vue"
import FormSelect from "@/components/ui/forms/FormSelect.vue"
import Message from "@/components/ui/Message.vue"
import Form from "@/components/ui/forms/Form.vue"
import ButtonSolid from "@/components/ui/buttons/ButtonSolid.vue"

import updateIcon from "@/assets/images/svg/download-alt.svg?raw"
import listIcon from "@/assets/images/svg/clipboard-blank.svg?raw"

const props = defineProps<{
  serverId: number
}>()

const httpServersApiService = inject(HTTP_SERVERS_API_SERVICE_KEY)!
const serverStore = useServerStore()
const userStore = useUserStore()
const { notify } = useNotification()
const { t } = useI18n()

const serverUpgradeForm = ref<InstanceType<typeof Form> | null>(null)
const selectedVersion = ref<string>("")
const isServerUpgrading = ref<boolean>(false)

/**
 * Gets the opened server.
 *
 * @returns The server, or `null` until it is loaded.
 */
const server = computed(() =>
  serverStore.getServer(props.serverId)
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
 * Lists the versions newer than the installed one. A loader without own versions has only `Latest`, it is always
 * offered: the upgrade downloads the current one again.
 *
 * @returns Options for the select field.
 */
const gameVersions = computed((): SelectOption[] => {
  const versions = serverStore.getLoaderVersions(props.serverId)

  if (versions.length === 1 && versions[0]?.toLowerCase() === "latest") {
    return versions.map(version => ({ value: version, label: version }))
  }

  const currentIndex = versions.findIndex(version => version === server.value?.version)
  // The newest version comes first. A version that is not in the list any more can be replaced by any other one.
  const newerVersions = currentIndex === -1 ? versions : versions.slice(0, currentIndex)

  return newerVersions.map(version => ({ value: version, label: version }))
})

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_SETTINGS_UPDATE}.
 */
const hasServerUpgradeAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_SETTINGS_UPDATE)
)

/**
 * Starts the upgrade to the chosen version. Its progress comes as live states, see {@link IWsServersApiService}.
 */
async function handleUpgrade(): Promise<void> {
  if (isServerUpgrading.value || !selectedVersion.value) return

  isServerUpgrading.value = true

  try {
    await httpServersApiService.upgradeOne(props.serverId, {
      version: selectedVersion.value
    })

    notify({
      type: "success",
      text: t("servers.server.settings.upgrade.success")
    })

    selectedVersion.value = ""
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.settings.upgrade.failed"))
    })
  } finally {
    isServerUpgrading.value = false
  }
}
</script>

<style scoped lang="scss">
.upgrade {
  min-height: 200px;

  .message {
    height: 100%;
    justify-content: center;
  }

  .form {
    display: flex;
    flex-direction: column;
    gap: $space-xl;
  }
}
</style>