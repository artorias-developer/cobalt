<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <Block class="servers">
    <div class="heading">
      <Header
        :icon="icon"
        :icon-color="iconColor"
        :title="title ?? $t('servers.list.title')"
        :description="description ?? $t('servers.list.description')"
        :size="size"
        :icon-filled="filled"
      />
      <TableSearch
        :table-id="tableStoreId"
        @search-change="handleSearchChange"
      />
    </div>
    <Table
      :access-denied="!hasServersViewAccess"
      :table-id="tableStoreId"
      :columns="columns"
      :rows="rows"
      :with-actions="true"
      @sort-change="handleSortChange"
    >
      <template #tableRowActions="{ row }">
        <template v-if="isTransientState(row.state)">
          <div class="status-icon">
            <Icon
              :icon="getStateIcon(row.state)"
              :base-color="isErrorState(row.state) ? 'red' : 'yellow'"
              :filled="true"
            />
            <span class="hint">{{ statusMessages[row.state] }}</span>
          </div>
        </template>
        <ButtonGhost
          v-if="isCancelable(row.state) && hasServerCancelAccess"
          :icon="stopIcon"
          base-color="red"
          hover-color="red"
          :filled="true"
          align="center"
          name="server-cancel-popup"
          @click="handleCancelServer(row.id)"
        />
        <ButtonGhost
          v-if="isServerAccessible(row.state) && hasServerUpdateAccess"
          :icon="editIcon"
          base-color="gray"
          hover-color="gray"
          :filled="true"
          align="center"
          name="server-edit-popup"
          @click="openEditServer(row.id)"
        />
        <RouteGhost
          v-if="isServerAccessible(row.state) && hasServerViewAccess"
          :icon="settingsIcon"
          base-color="gray"
          hover-color="gray"
          :filled="true"
          align="center"
          name="server-settings"
          :to="`/servers/${row.gameName}/${row.id}`"
        />
        <ButtonGhost
          v-if="isDeletable(row.state) && hasServersDeleteAccess"
          :icon="trashIcon"
          base-color="red"
          hover-color="red"
          :filled="true"
          align="center"
          name="server-delete-popup"
          @click="handleDeleteServer(row.id)"
        />
      </template>
      <template #footerActions>
        <ButtonSolid
          v-if="hasServersCreateAccess"
          :text="$t('common.create')"
          color="blue"
          name="server-create-popup"
          @click="openCreateServer"
        />
        <ButtonSolid
          v-if="hasSelected && hasServersDeleteAccess"
          :text="$t('common.delete')"
          color="gray"
          name="servers-delete-popup"
          @click="handleDeleteSelected"
        />
      </template>
      <template #footerPagination>
        <TablePagination
          :current-page="pageData?.page ?? 1"
          :prev-page="pageData?.page && pageData.page > 1 ? pageData.page - 1 : undefined"
          :next-page="pageData?.page && pageData?.pages && pageData.page < pageData.pages ? pageData.page + 1 : undefined"
          @page-change="handlePageChange"
        />
      </template>
      <template #footerCounter>
        <TableCounter
          :total="pageData?.total ?? 0"
        />
      </template>
    </Table>
  </Block>
  <Popup ref="createServerPopup" class="create-server-popup">
    <template #content="{ close }">
      <template v-if="createServerStep === 1">
        <Header
          :icon="serversIcon"
          icon-color="blue"
          :title="$t('servers.list.popups.create.step1.title')"
          :description="$t('servers.list.popups.create.step1.description')"
          size="large"
          :icon-filled="true"
        />
        <Form
          ref="step1Form"
          class="form"
          :on-submit="() => step1Form?.validate() && (createServerStep = 2)"
        >
          <FormRadioList
            v-model="createSelectedGame"
            :options="gameOptions"
            :searchable="true"
            :required="true"
            :validationName="$t('servers.list.popups.create.step1.game.label')"
            name="server-game"
            @update:model-value="createSelectedLoader = undefined; createSelectedVersion = undefined"
          />
        </Form>
        <div class="actions">
          <ButtonSolid
            :text="$t('common.close')"
            color="gray"
            @click="close"
          />
          <ButtonSolid
            :text="$t('common.next')"
            color="blue"
            name="server-next-step"
            @click="step1Form?.validate() && (createServerStep = 2)"
          />
        </div>
      </template>
      <template v-else-if="createServerStep === 2">
        <Header
          :icon="serversIcon"
          icon-color="blue"
          :title="$t('servers.list.popups.create.step2.title')"
          :description="$t('servers.list.popups.create.step2.description')"
          size="large"
          :icon-filled="true"
        />
        <Form
          id="create-server-form"
          ref="step2Form"
          class="form"
          :on-submit="() => step2Form?.validate() && handleCreateServer(close)"
        >
          <div class="selected-game" v-if="selectedGameEntity">
            <img
              :src="selectedGameModule?.icon"
              :alt="selectedGameModule?.displayName"
              class="game-icon"
            />
            <div class="game-info">
              <h3>{{ selectedGameModule?.displayName }}</h3>
              <p>{{ $t(`games.${selectedGameEntity?.name}.description`) }}</p>
            </div>
          </div>
          <FormInput
            v-model="createServerName"
            :validationName="$t('servers.list.popups.create.step2.name.label')"
            :label="$t('servers.list.popups.create.step2.name.label')"
            :placeholder="$t('servers.list.popups.create.step2.name.placeholder')"
            name="server-name"
            :required="true"
          />
          <FormSelect
            v-model="createSelectedLoader"
            :options="loaderOptions"
            :validationName="$t('servers.list.popups.create.step2.loader.label')"
            :label="$t('servers.list.popups.create.step2.loader.label')"
            :placeholder="$t('servers.list.popups.create.step2.loader.placeholder')"
            :required="true"
            name="server-loader"
            @update:model-value="createSelectedVersion = undefined"
          />
          <FormSelect
            v-model="createSelectedVersion"
            :options="versionOptions"
            :validationName="$t('servers.list.popups.create.step2.version.label')"
            :label="$t('servers.list.popups.create.step2.version.label')"
            :placeholder="$t('servers.list.popups.create.step2.version.placeholder')"
            :required="true"
            :disabled="!createSelectedLoader"
            name="server-version"
          />
        </Form>
        <div class="actions">
          <div class="left">
            <ButtonSolid
              :text="$t('common.close')"
              color="gray"
              @click="close"
            />
          </div>
          <div class="right">
            <ButtonSolid
              :text="$t('common.back')"
              color="gray"
              @click="createServerStep = 1"
            />
            <ButtonSolid
              submit
              form="create-server-form"
              :text="$t('common.create')"
              color="blue"
              name="server-create"
              :is-loading="isServerCreating"
            />
          </div>
        </div>
      </template>
    </template>
  </Popup>
  <Popup ref="editServerPopup" class="edit-server-popup">
    <template #content="{ close }">
      <Header
        :icon="serversIcon"
        icon-color="blue"
        :title="$t('servers.list.popups.edit.title')"
        :description="$t('servers.list.popups.edit.description')"
        size="large"
        :icon-filled="true"
      />
      <Form
        id="edit-server-form"
        ref="editServerForm"
        class="form"
        :on-submit="() => editServerForm?.validate() && handleEditServer(close)"
      >
        <FormInput
          v-model="editServerName"
          :validationName="$t('servers.list.popups.create.step2.name.label')"
          :label="$t('servers.list.popups.create.step2.name.label')"
          :placeholder="$t('servers.list.popups.create.step2.name.placeholder')"
          name="server-name"
          :required="true"
        />
      </Form>
      <div class="actions">
        <ButtonSolid
          :text="$t('common.close')"
          color="gray"
          @click="close"
        />
        <ButtonSolid
          submit
          form="edit-server-form"
          :text="$t('common.save')"
          color="blue"
          name="server-update"
          :is-loading="isServerEditing"
        />
      </div>
    </template>
  </Popup>
  <PopupConfirm ref="deleteConfirmPopup"/>
  <PopupConfirm
    ref="cancelConfirmPopup"
    :title="$t('servers.list.popups.cancel.title')"
    :message="$t('servers.list.popups.cancel.message')"
  />
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { ref, computed, inject, onMounted, onUnmounted } from "vue"
import { useNotification } from "@kyvg/vue3-notification"

import { useServerConsoleStore, useTableStore, useUserStore } from "@/stores"
import {
  LOCALE_HELPER_KEY,
  HTTP_SERVERS_API_SERVICE_KEY,
  HTTP_GAMES_API_SERVICE_KEY,
  WS_SERVERS_API_SERVICE_KEY,
  GameModules
} from "@/constants"
import { PermissionEnum, ServerStateEnum } from "@/types"
import type {
  ServersPageEntity,
  GameEntity,
  Color,
  BlockHeaderSize,
  TableColumn,
  ServerTableRow,
  ServersPageRequest,
  RadioOption,
  SelectOption,
  ServerStateEntity,
  WsMessageEntity
} from "@/types"
import { getErrorMessage, getErrorStatus } from "@/helpers"

import Block from "@/components/ui/Block.vue"
import Icon from "@/components/ui/Icon.vue"
import Header from "@/components/ui/Header.vue"
import Popup from "@/components/ui/Popup.vue"
import FormInput from "@/components/ui/forms/FormInput.vue"
import FormSelect from "@/components/ui/forms/FormSelect.vue"
import ButtonGhost from "@/components/ui/buttons/ButtonGhost.vue"
import RouteGhost from "@/components/ui/routes/RouteGhost.vue"
import ButtonSolid from "@/components/ui/buttons/ButtonSolid.vue"
import Table from "@/components/ui/tables/Table.vue"
import TablePagination from "@/components/ui/tables/TablePagination.vue"
import TableCounter from "@/components/ui/tables/TableCounter.vue"
import TableSearch from "@/components/ui/tables/TableSearch.vue"
import FormRadioList from "@/components/ui/forms/FormRadioList.vue"
import Form from "@/components/ui/forms/Form.vue"
import PopupConfirm from "@/components/widgets/popups/PopupConfirm.vue"

import serversIcon from "@/assets/images/svg/servers.svg?raw"
import editIcon from "@/assets/images/svg/edit.svg?raw"
import settingsIcon from "@/assets/images/svg/settings.svg?raw"
import trashIcon from "@/assets/images/svg/trash.svg?raw"
import errorIcon from "@/assets/images/svg/error.svg?raw"
import clockIcon from "@/assets/images/svg/clock.svg?raw"
import stopIcon from "@/assets/images/svg/stop.svg?raw"

withDefaults(defineProps<{
  icon?: string
  iconColor?: Color
  title?: string
  description?: string
  size?: BlockHeaderSize
  filled?: boolean
}>(), {
  icon: serversIcon,
  iconColor: "blue",
  size: "large",
  filled: true
})

const localeHelper = inject(LOCALE_HELPER_KEY)!
const httpServersApiService = inject(HTTP_SERVERS_API_SERVICE_KEY)!
const httpGamesApiService = inject(HTTP_GAMES_API_SERVICE_KEY)!
const wsServersApiService = inject(WS_SERVERS_API_SERVICE_KEY)!
const tableStore = useTableStore()
const userStore = useUserStore()
const serverConsoleStore = useServerConsoleStore()
const { notify } = useNotification()
const { t } = useI18n()

const pageData = ref<ServersPageEntity | null>(null)
const games = ref<GameEntity[]>([])
const tableStoreId = "servers"

const step1Form = ref<InstanceType<typeof Form> | null>(null)
const step2Form = ref<InstanceType<typeof Form> | null>(null)

const createServerPopup = ref<InstanceType<typeof Popup> | null>(null)
const createServerStep = ref(1)

const createSelectedGame = ref<number | undefined>(undefined)
const createSelectedLoader = ref<number | undefined>(undefined)
const createSelectedVersion = ref<string | undefined>(undefined)
const createServerName = ref<string>("")
const isServerCreating = ref<boolean>(false)

const editServerForm = ref<InstanceType<typeof Form> | null>(null)
const editServerPopup = ref<InstanceType<typeof Popup> | null>(null)
const editServerId = ref<number | null>(null)
const editServerName = ref<string>("")
const isServerEditing = ref<boolean>(false)

const deleteConfirmPopup = ref<InstanceType<typeof PopupConfirm> | null>(null)
const cancelConfirmPopup = ref<InstanceType<typeof PopupConfirm> | null>(null)

const statusMessages: Record<ServerStateEnum, string> = {
  [ServerStateEnum.PENDING]: t("servers.list.state.pending"),
  [ServerStateEnum.INSTALLATION]: t("servers.list.state.installation.started"),
  [ServerStateEnum.INSTALL_FAILED]: t("servers.list.state.installation.failed"),
  [ServerStateEnum.INSTALL_CANCELED]: t("servers.list.state.installation.canceled"),
  [ServerStateEnum.INSTALLED]: "",
  [ServerStateEnum.UPGRADING]: t("servers.list.state.upgrading.started"),
  [ServerStateEnum.UPGRADE_FAILED]: t("servers.list.state.upgrading.failed"),
  [ServerStateEnum.UPGRADE_CANCELED]: t("servers.list.state.upgrading.canceled"),
  [ServerStateEnum.DELETING]: t("servers.list.state.deletion.started"),
  [ServerStateEnum.DELETE_FAILED]: t("servers.list.state.deletion.failed")
}

const columns: TableColumn<ServerTableRow>[] = [
  {
    field: "game",
    type: "icon-text",
    params: {
      label: {
        value: t("servers.list.columns.game"),
        highlighted: true
      },
      sorting: {
        sortable: true,
        default: false,
        field: "game_id"
      },
      iconField: "gameIcon",
      iconSize: "medium"
    }
  },
  {
    field: "version",
    type: "tag",
    params: {
      label: {
        value: t("servers.list.columns.version")
      },
      sorting: {
        sortable: true,
        default: false,
        field: "version"
      },
      color: "green"
    }
  },
  {
    field: "loader",
    type: "tag",
    params: {
      label: {
        value: t("servers.list.columns.loader")
      },
      sorting: {
        sortable: true,
        default: false,
        field: "loader_id"
      },
      color: "yellow"
    }
  },
  {
    field: "name",
    type: "text",
    params: {
      label: {
        value: t("servers.list.columns.name"),
        highlighted: false
      },
      sorting: {
        sortable: true,
        default: false,
        field: "name"
      }
    }
  },
  {
    field: "created_at",
    type: "text",
    params: {
      label: {
        value: t("servers.list.columns.createdAt"),
        highlighted: false
      },
      sorting: {
        sortable: true,
        default: false,
        field: "created_at"
      }
    }
  }
]

/**
 * Loads a page of servers with the page, search and sorting of {@link useTableStore}.
 */
async function fetchServers(): Promise<void> {
  const sort = tableStore.getSort(tableStoreId)
  const page = tableStore.getPage(tableStoreId)
  const search = tableStore.getSearch(tableStoreId)

  try {
    pageData.value = await httpServersApiService.getPage({
      page: page,
      search: search || undefined,
      sort_field: sort?.field as ServersPageRequest["sort_field"],
      sort_direction: sort?.direction
    })
  } catch (error: unknown) {
    // The last page disappears when all its rows are deleted.
    if (getErrorStatus(error) === 404 && page > 1) {
      tableStore.setPage(tableStoreId, page - 1)
      return fetchServers()
    }

    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.list.fetch.error"))
    })
    pageData.value = null;
  }
}

/**
 * Loads all games for the form, page by page.
 */
async function fetchGames(): Promise<void> {
  try {
    let currentPage = 1
    let totalPages = 1
    const allGames: GameEntity[] = []

    do {
      const page = await httpGamesApiService.getPage({
        page: currentPage,
        limit: 100
      })

      allGames.push(...page.games)
      totalPages = page.pages
      currentPage++
    } while (currentPage <= totalPages)

    games.value = allGames
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.list.games.fetch.error"))
    })
  }
}

/**
 * Opens another page of the table.
 *
 * @param page - Page number, starts at 1.
 */
function handlePageChange(page: number): void {
  tableStore.setPage(tableStoreId, page)
  fetchServers()
}

/**
 * Loads the rows again. {@link Table} has already put the new sorting into the store.
 */
function handleSortChange(): void {
  fetchServers()
}

/**
 * Loads the rows again from the first page, the current one may not exist in the found rows.
 */
function handleSearchChange(): void {
  tableStore.setPage(tableStoreId, 1)
  fetchServers()
}

/**
 * Asks before deleting a server.
 *
 * @param serverId - ID of the server.
 */
function handleDeleteServer(serverId: number): void {
  deleteConfirmPopup.value?.open(async () => await deleteServer(serverId))
}

/**
 * Deletes a server, see {@link IHttpServersApiService.deleteOne}.
 *
 * @param serverId - ID of the server.
 */
async function deleteServer(serverId: number): Promise<void> {
  try {
    await httpServersApiService.deleteOne(serverId)

    notify({
      type: "success",
      text: t("servers.list.delete.success")
    })

    serverConsoleStore.clear(serverId)
    tableStore.removeSelected(tableStoreId, [serverId])
    fetchServers()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.list.delete.error"))
    })
  }
}

/**
 * Asks before deleting the selected servers.
 */
function handleDeleteSelected(): void {
  deleteConfirmPopup.value?.open(async () => await deleteSelected())
}

/**
 * Deletes the selected servers of all pages in one request.
 */
async function deleteSelected(): Promise<void> {
  const selected = [...tableStore.getSelected(tableStoreId)] as number[]

  try {
    await httpServersApiService.deleteMany(selected)

    selected.forEach(id => serverConsoleStore.clear(id))

    notify({
      type: "success",
      text: t("servers.list.deleteSelected.success")
    })

    tableStore.clearSelected(tableStoreId)
    fetchServers()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.list.deleteSelected.error"))
    })
  }
}

/**
 * Asks before canceling an installation or an upgrade.
 *
 * @param serverId - ID of the server.
 */
function handleCancelServer(serverId: number): void {
  cancelConfirmPopup.value?.open(async () => await cancelServer(serverId))
}

/**
 * Cancels an installation or an upgrade. The table is not loaded again, the new state comes as a live event.
 *
 * @param serverId - ID of the server.
 */
async function cancelServer(serverId: number): Promise<void> {
  try {
    await httpServersApiService.cancelOne(serverId)

    notify({
      type: "success",
      text: t("servers.list.cancel.success")
    })
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.list.cancel.error"))
    })
  }
}

/**
 * Empties the form after the creation. Closing the popup does not empty it, the typed values stay.
 */
function resetCreateServerForm(): void {
  createServerStep.value = 1
  createSelectedGame.value = undefined
  createSelectedLoader.value = undefined
  createSelectedVersion.value = undefined
  createServerName.value = ""
}

/**
 * Empties the form after saving.
 */
function resetEditServerForm(): void {
  editServerId.value = null
  editServerName.value = ""
}

/**
 * Creates a server from the form and loads the table again.
 *
 * @param close - Closes the popup, called only on success.
 */
async function handleCreateServer(close: () => void): Promise<void> {
  if (isServerCreating.value) return

  isServerCreating.value = true

  try {
    await httpServersApiService.createOne({
      name: createServerName.value,
      game_id: createSelectedGame.value as number,
      loader_id: createSelectedLoader.value as number,
      version: createSelectedVersion.value!
    })

    notify({
      type: "success",
      text: t("servers.list.create.success")
    })

    close()
    resetCreateServerForm()
    fetchServers()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.list.create.error"))
    })
  } finally {
    isServerCreating.value = false
  }
}

/**
 * Saves the changed server and loads the table again.
 *
 * @param close - Closes the popup, called only on success.
 */
async function handleEditServer(close: () => void): Promise<void> {
  if (isServerEditing.value || !editServerId.value) return

  isServerEditing.value = true

  try {
    await httpServersApiService.updateOne(editServerId.value, {
      name: editServerName.value
    })

    notify({
      type: "success",
      text: t("servers.list.update.success")
    })

    close()
    resetEditServerForm()
    fetchServers()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.list.update.error"))
    })
  } finally {
    isServerEditing.value = false
  }
}

/**
 * Opens the form for a new server on its first step.
 */
function openCreateServer(): void {
  createServerStep.value = 1
  createServerPopup.value?.open()
}

/**
 * Opens the form and loads the current values, the row may be out of date.
 *
 * @param serverId - ID of the server.
 */
async function openEditServer(serverId: number): Promise<void> {
  try {
    const server = await httpServersApiService.getOne(serverId)

    editServerId.value = server.id
    editServerName.value = server.name

    editServerPopup.value?.open()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.list.server.fetch.error"))
    })
  }
}


/**
 * Applies a live change to the row of the server. A deleted server leaves the page; the page is loaded again only
 * when it becomes empty.
 *
 * @param event - Message with the changed fields.
 */
function handleStateUpdate(event: WsMessageEntity<ServerStateEntity>): void {
  if (!pageData.value) return

  const server = pageData.value.servers.find(server => server.id === event.data.server_id)

  if (server) {
    if (event.data.deleted) {
      pageData.value.servers = pageData.value.servers.filter(({ id }) => id !== server.id)
      pageData.value.total--

      if (pageData.value.servers.length === 0) fetchServers()

      return
    }

    if (event.data.state !== undefined) {
      server.state = event.data.state
    }

    if (event.data.version !== undefined) {
      server.version = event.data.version
    }
  }
}

/**
 * Checks whether the row shows a state icon in place of its actions.
 *
 * @param state - State of the server.
 * @returns `true` for every state except `INSTALLED`.
 */
function isTransientState(state: ServerStateEnum): boolean {
  return state !== ServerStateEnum.INSTALLED
}

/**
 * Checks whether something is running with the server.
 *
 * @param state - State of the server.
 * @returns `true` for `PENDING`, `INSTALLATION`, `UPGRADING` and `DELETING`.
 */
function isInProgressState(state: ServerStateEnum): boolean {
  return (
    state === ServerStateEnum.PENDING ||
    state === ServerStateEnum.INSTALLATION ||
    state === ServerStateEnum.UPGRADING ||
    state === ServerStateEnum.DELETING
  )
}

/**
 * Checks whether the last operation failed. A canceled one is not an error and is yellow.
 *
 * @param state - State of the server.
 * @returns `true` for `INSTALL_FAILED`, `UPGRADE_FAILED` and `DELETE_FAILED`.
 */
function isErrorState(state: ServerStateEnum): boolean {
  return (
    state === ServerStateEnum.INSTALL_FAILED ||
    state === ServerStateEnum.UPGRADE_FAILED ||
    state === ServerStateEnum.DELETE_FAILED
  )
}

/**
 * Checks whether the page of the server can be opened. A server with a failed or canceled upgrade still works
 * with its old version.
 *
 * @param state - State of the server.
 * @returns `true` for `INSTALLED`, `UPGRADING`, `UPGRADE_FAILED` and `UPGRADE_CANCELED`.
 */
function isServerAccessible(state: ServerStateEnum): boolean {
  return (
    state === ServerStateEnum.INSTALLED ||
    state === ServerStateEnum.UPGRADING ||
    state === ServerStateEnum.UPGRADE_FAILED ||
    state === ServerStateEnum.UPGRADE_CANCELED
  )
}

/**
 * Checks whether the server can be deleted. A running operation has to be canceled first.
 *
 * @param state - State of the server.
 * @returns `true` for `INSTALLED`, the failed and the canceled states.
 */
function isDeletable(state: ServerStateEnum): boolean {
  return (
    state === ServerStateEnum.INSTALLED ||
    state === ServerStateEnum.INSTALL_FAILED ||
    state === ServerStateEnum.INSTALL_CANCELED ||
    state === ServerStateEnum.UPGRADE_FAILED ||
    state === ServerStateEnum.UPGRADE_CANCELED ||
    state === ServerStateEnum.DELETE_FAILED
  )
}

/**
 * Checks whether the last operation was canceled by a user.
 *
 * @param state - State of the server.
 * @returns `true` for `INSTALL_CANCELED` and `UPGRADE_CANCELED`.
 */
function isCanceledState(state: ServerStateEnum): boolean {
  return state === ServerStateEnum.INSTALL_CANCELED || state === ServerStateEnum.UPGRADE_CANCELED
}

/**
 * Chooses the icon of a state: a clock while something is running, a cross after a cancel, a warning after an error.
 *
 * @param state - State of the server.
 * @returns SVG markup.
 */
function getStateIcon(state: ServerStateEnum): string {
  if (isInProgressState(state)) return clockIcon
  if (isCanceledState(state)) return errorIcon
  return errorIcon
}

/**
 * Checks whether the running operation can be canceled. A deletion cannot.
 *
 * @param state - State of the server.
 * @returns `true` for `PENDING`, `INSTALLATION` and `UPGRADING`.
 */
function isCancelable(state: ServerStateEnum): boolean {
  return isInProgressState(state)
}

/**
 * Turns the servers into rows. The texts and icons of the games come from {@link GameModules}, the backend knows
 * only the module names.
 *
 * @returns Rows for {@link Table}.
 */
const rows = computed((): Array<ServerTableRow> =>
  pageData.value?.servers.map(server => {
    const gameModule = GameModules[server.game.name]
    const loaderModule = gameModule?.loaders[server.loader.name]

    return {
      id: server.id,
      game: gameModule?.displayName,
      gameIcon: gameModule?.icon,
      gameName: server.game.name,
      version: server.version,
      loader: loaderModule?.displayName,
      name: server.name,
      state: server.state,
      created_at: localeHelper.formatDateTime(server.created_at)
    }
  }) ?? [])

/**
 * Checks whether rows are selected. It reads the selection version, because changes inside a `Set` are not noticed,
 * see {@link useTableStore.getSelectionVersion}.
 *
 * @returns `true` if at least one row of any page is selected.
 */
const hasSelected = computed((): boolean => {
  void tableStore.getSelectionVersion(tableStoreId)
  return tableStore.getSelected(tableStoreId).size > 0
})

/**
 * Finds the game chosen in the form.
 *
 * @returns The game, or `undefined` if none is chosen.
 */
const selectedGameEntity = computed((): GameEntity | undefined =>
  games.value.find(game => game.id === createSelectedGame.value)
)

/**
 * Finds the texts and the icon of the chosen game.
 *
 * @returns Entry of {@link GameModules}, or `undefined` if none is chosen.
 */
const selectedGameModule = computed(() =>
  selectedGameEntity.value
    ? GameModules[selectedGameEntity.value.name]
    : undefined
)

/**
 * Lists the games with their icons.
 *
 * @returns Options for {@link FormRadioList}.
 */
const gameOptions = computed((): RadioOption[] =>
  games.value.map(game => {
    const gameModule = GameModules[game.name]!

    return {
      value: game.id,
      title: gameModule.displayName,
      description: t(`games.${game.name}.description`),
      icon: gameModule.icon,
      sort_number: gameModule.sort_number
    }
  }).sort(
    (a, b) => a.sort_number - b.sort_number
  )
)

/**
 * Lists the loaders of the chosen game.
 *
 * @returns Options for the select field, empty without a game.
 */
const loaderOptions = computed((): SelectOption[] => {
  const game = selectedGameEntity.value
  if (!game) return []

  const gameModule = GameModules[game.name]!

  return game.loaders.map(loader => {
    const loaderModule = gameModule.loaders[loader.name]!

    return {
      value: loader.id,
      label: loaderModule.displayName
    }
  }).sort(
    (a, b) => a.label.localeCompare(b.label)
  )
})

/**
 * Lists the versions of the chosen loader.
 *
 * @returns Options for the select field, empty without a loader.
 */
const versionOptions = computed((): SelectOption[] => {
  const loader = selectedGameEntity.value?.loaders.find(loader => loader.id === createSelectedLoader.value)
  return loader?.versions.map(version => ({
    value: version,
    label: version
  })) ?? []
})

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVERS_VIEW}.
 */
const hasServersViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVERS_VIEW)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVERS_CREATE}.
 */
const hasServersCreateAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVERS_CREATE)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_UPDATE}.
 */
const hasServerUpdateAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_UPDATE)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVERS_DELETE}.
 */
const hasServersDeleteAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVERS_DELETE)
)

/**
 * Checks the right to cancel an operation. The backend has the same rule: who may start it may cancel it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVERS_CREATE} or {@link PermissionEnum.SERVER_SETTINGS_UPDATE}.
 */
const hasServerCancelAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVERS_CREATE) ||
  userStore.hasPermission(PermissionEnum.SERVER_SETTINGS_UPDATE)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_VIEW}.
 */
const hasServerViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_VIEW)
)

onMounted(() => {
  if (hasServersViewAccess.value) {
    fetchServers()
    wsServersApiService.subscribeStates(handleStateUpdate, fetchServers)
  }

  if (hasServersCreateAccess.value) {
    fetchGames()
  }
})

onUnmounted(() => {
  tableStore.clear(tableStoreId)
  wsServersApiService.unsubscribeStates(handleStateUpdate, fetchServers)
})
</script>

<style scoped lang="scss">
.servers {
  min-height: calc(82px + 40px + (82px * 4) + 83px);

  .heading {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: $space-xl;
    padding: $space-xl;
  }
}

@media (max-width: 768px) {
  .servers {
    min-height: calc(121px + 40px + (68px * 4) + 93px);

    .heading {
      flex-direction: column;
      align-items: flex-start;
      justify-content: unset;
      gap: $space-lg;
      padding: $space-lg;

      .search {
        width: 100%;
      }
    }
  }
}
</style>

<style lang="scss">
.create-server-popup {
  .form {
    flex: 1;
    min-height: 0;
  }

  .selected-game {
    display: flex;
    align-items: center;
    gap: $space-xl;
    padding: $space-xl;
    background-color: var(--color-block-alt);
    border-radius: 12px;

    .game-icon {
      width: 40px;
      height: 40px;
      object-fit: contain;
      flex-shrink: 0;
    }

    .game-info {
      display: flex;
      flex-direction: column;
      gap: $space-sm;

      h3 {
        font-size: $font-md;
        font-weight: 600;
        color: var(--color-title);
      }

      p {
        font-size: $font-sm;
        font-weight: 600;
        color: var(--color-description);
        line-height: unset;
      }
    }
  }

  .radio-list {
    flex: 1;
    min-height: 0;

    .options {
      overflow-y: auto;
      @include scrollbar();
    }
  }

  .actions {
    width: 100%;
    display: flex;
    justify-content: space-between;
    gap: $space-xl;

    .right {
      display: flex;
      gap: $space-md;
    }
  }
}

.edit-server-popup {
  .form {
    flex: 1;
    min-height: 0;
  }

  .actions {
    width: 100%;
    display: flex;
    justify-content: space-between;
    gap: $space-xl;
  }
}

@media (max-width: 768px) {
  .create-server-popup {
    .selected-game {
      gap: $space-lg;
      padding: $space-lg;
    }

    .actions {
      gap: $space-md;
    }
  }

  .edit-server-popup {
    .actions {
      gap: $space-md;
    }
  }
}
</style>