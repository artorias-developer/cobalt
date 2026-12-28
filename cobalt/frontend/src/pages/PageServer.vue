<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <div
    v-if="hasServerViewAccess"
    class="page"
    :class="server?.game.name"
    data-id="813b82c9a543e133113b5ddfe6bfd09037718b49d8"
  >
    <div class="heading">
      <div class="info">
        <h1>{{ server?.name || $t("common.unknown") }}</h1>
        <div class="tags">
          <span
            v-for="tag in tags"
            :key="tag.label"
            class="tag"
            :class="tag.class"
          >
            {{ tag.label }}
          </span>
        </div>
      </div>
    </div>
    <component
      v-if="serverComponent"
      :is="serverComponent"
      :server-id="serverId"
    />
  </div>
  <NotFound v-else/>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { computed, onMounted, inject, onUnmounted } from "vue"
import { useRoute, useRouter } from "vue-router"
import { useNotification } from "@kyvg/vue3-notification"
import type { Component } from "vue"

import { useUserStore, useServerStore } from "@/stores"
import {
  GameModules,
  HTTP_SERVERS_API_SERVICE_KEY,
  HTTP_GAMES_API_SERVICE_KEY,
  WS_SERVERS_API_SERVICE_KEY
} from "@/constants"
import { PermissionEnum, ServerStateEnum } from "@/types"
import type { Tag, ServerEntity, ServerStatusEntity, ServerStateEntity, WsMessageEntity } from "@/types"

import NotFound from "@/components/widgets/NotFound.vue"

import BarotraumaPageServer from "@/pages/games/barotrauma/PageServer.vue"
import DontStarveTogetherPageServer from "@/pages/games/dont-starve-together/PageServer.vue"
import FactorioPageServer from "@/pages/games/factorio/PageServer.vue"
import MinecraftPageServer from "@/pages/games/minecraft/PageServer.vue"
import ProjectZomboidPageServer from "@/pages/games/project-zomboid/PageServer.vue"
import RimWorldPageServer from "@/pages/games/rim-world/PageServer.vue"
import SevenDaysToDiePageServer from "@/pages/games/seven-days-to-die/PageServer.vue"
import TerrariaPageServer from "@/pages/games/terraria/PageServer.vue"
import { getErrorMessage } from "@/helpers"

const gameComponents: Record<string, Component> = {
  barotrauma: BarotraumaPageServer,
  dont_starve_together: DontStarveTogetherPageServer,
  factorio: FactorioPageServer,
  minecraft: MinecraftPageServer,
  project_zomboid: ProjectZomboidPageServer,
  rim_world: RimWorldPageServer,
  seven_days_to_die: SevenDaysToDiePageServer,
  terraria: TerrariaPageServer
}

const httpGamesApiService = inject(HTTP_GAMES_API_SERVICE_KEY)!
const httpServersApiService = inject(HTTP_SERVERS_API_SERVICE_KEY)!
const wsServersApiService = inject(WS_SERVERS_API_SERVICE_KEY)!
const userStore = useUserStore()
const serverStore = useServerStore()
const { notify } = useNotification()
const { t } = useI18n()
const route = useRoute()
const router = useRouter()

/**
 * Loads the server into {@link useServerStore}, the blocks of the page read it from there.
 */
async function fetchServer(): Promise<void> {
  try {
    const data = await httpServersApiService.getOne(serverId.value)
    serverStore.setServer(serverId.value, data)
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.fetch.error"))
    })
  }
}

/**
 * Loads the container status and sets the address players connect to.
 */
async function fetchServerControls(): Promise<void> {
  try {
    const data = await httpServersApiService.status(serverId.value)
    serverStore.setStatus(serverId.value, data)
    serverStore.setHostname(serverId.value, window.location.hostname)
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.overview.control.fetch.error"))
    })
  }
}

/**
 * Loads the versions for the upgrade list, only for a user who can upgrade the server. The server has to be loaded
 * first: its game and loader are needed.
 */
async function fetchLoaderVersions(): Promise<void> {
  const currentServer = server.value
  if (!currentServer || !userStore.hasPermission(PermissionEnum.SERVER_SETTINGS_UPDATE)) return

  try {
    const game = await httpGamesApiService.getOne(currentServer.game.id)
    const loader = game.loaders.find(loader => loader.id === currentServer.loader.id)

    serverStore.setLoaderVersions(serverId.value, loader?.versions ?? [])
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.loader.versions.fetch.error"))
    })
  }
}

/**
 * Applies a live change of a server to the store. The events of all servers come here, others are skipped.
 *
 * @param event - Message with the changed fields.
 */
async function handleStateUpdate(event: WsMessageEntity<ServerStateEntity>): Promise<void> {
  const currentServer = server.value

  if (!currentServer) return
  if (currentServer.id !== event.data.server_id) return

  if (event.data.deleted) {
    await router.push("/servers")
    return
  }

  if (event.data.version !== undefined) {
    serverStore.setVersion(serverId.value, event.data.version)
  }

  if (event.data.running !== undefined) {
    serverStore.setRunning(serverId.value, event.data.running)
  }

  if (event.data.state !== undefined) {
    serverStore.setState(serverId.value, event.data.state)
  }
}

/**
 * Loads the server and its status again after a lost connection, the changes made meanwhile were not received.
 */
async function handleReconnect(): Promise<void> {
  await Promise.all([
    fetchServer(),
    fetchServerControls()
  ])
}

/**
 * Chooses the page of the game.
 *
 * @returns Component, or `null` if the address has an unknown game.
 */
const serverComponent = computed((): Component | null =>
  gameComponents[route.params.game as string] ?? null
)

/**
 * Reads the server from the address.
 *
 * @returns Server ID, `NaN` if the address is wrong.
 */
const serverId = computed((): number =>
  Number(route.params.server_id)
)

/**
 * Gets the opened server.
 *
 * @returns The server, or `null` until it is loaded.
 */
const server = computed((): ServerEntity | null =>
  serverStore.getServer(serverId.value)
)

/**
 * Gets the container status of the opened server.
 *
 * @returns The status, or `null` until it is loaded.
 */
const status = computed((): ServerStatusEntity | null =>
  serverStore.getStatus(serverId.value)
)

/**
 * Builds the labels under the server name: state, game, loader and version.
 *
 * @returns Labels with their CSS classes.
 */
const tags = computed((): Tag[] => {
  const gameName = server.value?.game.name ?? ""
  const loaderName = server.value?.loader.name ?? ""

  const statusTag: Tag = server.value?.state === ServerStateEnum.UPGRADING
    ? { label: t("servers.server.status.upgrading"), class: "yellow" }
    : {
      label: status.value?.running ? t("servers.server.status.online") : t("servers.server.status.offline"),
      class: status.value?.running ? "green" : "red"
    }

  return [
    statusTag,
    {
      label: GameModules[gameName]?.displayName
    },
    {
      label: GameModules[gameName]?.loaders[loaderName]?.displayName
    },
    {
      label: server.value?.version
    }
  ].filter(
    tag => tag.label != undefined
  )
})

/**
 * Checks the right to open this page. Without it the page shows a message instead of the content,
 * the backend refuses the data as well.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_VIEW}.
 */
const hasServerViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_VIEW)
)

onMounted(async (): Promise<void> => {
  if (hasServerViewAccess.value) {
    // Before the requests: the page can be left while they are running.
    wsServersApiService.subscribeStates(handleStateUpdate, handleReconnect)

    await fetchServer()

    if (server.value?.state === ServerStateEnum.UPGRADE_FAILED) {
      notify({
        type: "error",
        text: t("servers.server.oneTime.upgrade.error")
      })
    }

    await Promise.all([
      fetchServerControls(),
      fetchLoaderVersions()
    ])
  }
})

onUnmounted(() => {
  wsServersApiService.unsubscribeStates(handleStateUpdate, handleReconnect)
})
</script>

<style scoped lang="scss">
.page {
  .heading {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: $space-xl;

    .info {
      display: flex;
      flex-direction: column;
      gap: $space-xl;

      h1 {
        color: var(--color-title);
        font-size: $font-xxxl;
        font-weight: 700;
      }

      .tags {
        display: flex;
        flex-wrap: wrap;
        gap: $space-md;

        .tag {
          color: var(--color-description);
          background-color: var(--color-gray-background);
          font-size: $font-md;
          font-weight: 600;
          padding: $space-sm $space-md;
          border-radius: 50px;

          &.green {
            color: var(--color-green);
            background-color: var(--color-green-background);
          }

          &.yellow {
            color: var(--color-yellow);
            background-color: var(--color-yellow-background);
          }

          &.red {
            color: var(--color-red);
            background-color: var(--color-red-background);
          }
        }
      }
    }
  }
}

@media (max-width: 1024px) {
  .page {
    .heading {
      margin-top: $space-xl;
    }
  }
}

@media (max-width: 768px) {
  .page {
    .heading {
      gap: $space-md;
      margin-top: $space-md;

      .info {
        gap: $space-md;

        h1 {
          font-size: $font-xxl;
        }

        .tags {
          .tag {
            font-size: $font-sm;
          }
        }
      }
    }
  }
}
</style>