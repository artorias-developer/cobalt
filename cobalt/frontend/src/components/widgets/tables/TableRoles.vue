<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <Block class="roles">
    <div class="heading">
      <Header
        :icon="icon"
        :icon-color="iconColor"
        :title="title ?? $t('roles.list.title')"
        :description="description ?? $t('roles.list.description')"
        :size="size"
        :icon-filled="filled"
      />
      <TableSearch
        :table-id="tableStoreId"
        @search-change="handleSearchChange"
      />
    </div>
    <Table
      :access-denied="!hasRolesViewAccess"
      :table-id="tableStoreId"
      :columns="columns"
      :rows="rows"
      :with-actions="true"
      @sort-change="handleSortChange"
    >
      <template #tableRowActions="{ row }">
        <ButtonGhost
          v-if="hasRolesUpdateAccess"
          :icon="editIcon"
          base-color="gray"
          hover-color="gray"
          :filled="true"
          align="center"
          name="role-edit-popup"
          @click="openEditRole(row.id)"
        />
        <ButtonGhost
          v-if="hasRolesDeleteAccess"
          :icon="trashIcon"
          base-color="red"
          hover-color="red"
          :filled="true"
          align="center"
          name="role-delete-popup"
          @click="handleDeleteRole(row.id)"
        />
      </template>
      <template #footerActions>
        <ButtonSolid
          v-if="hasRolesCreateAccess"
          :text="$t('common.create')"
          color="blue"
          name="role-create-popup"
          @click="openCreateRole"
        />
        <ButtonSolid
          v-if="hasSelected && hasRolesDeleteAccess"
          :text="$t('common.delete')"
          color="gray"
          name="roles-delete-popup"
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
  <Popup ref="createRolePopup" class="create-role-popup">
    <template #content="{ close }">
      <Header
        :icon="rolesIcon"
        icon-color="blue"
        :title="$t('roles.list.popups.create.title')"
        :description="$t('roles.list.popups.create.description')"
        size="large"
        :icon-filled="true"
      />
      <Form
        id="create-role-form"
        ref="createRoleForm"
        class="form"
        :on-submit="() => createRoleForm?.validate() && handleCreateRole(close)"
      >
        <FormInput
          v-model="roleName"
          :validationName="$t('roles.list.popups.name.label')"
          :label="$t('roles.list.popups.name.label')"
          :placeholder="$t('roles.list.popups.name.placeholder')"
          name="role-name"
          :required="true"
        />
        <div class="permissions">
          <div
            v-for="group in permissionGroups"
            :key="group.label"
            class="group"
          >
            <span class="title" @click="toggleGroup(group, selectedPermissions)">{{ group.label }}</span>
            <FormCheckbox
              v-for="permission in group.permissions"
              :key="permission.value"
              :label="permission.label"
              :model-value="selectedPermissions.includes(permission.value)"
              @update:model-value="togglePermission(selectedPermissions, permission.value, $event)"
            />
          </div>
        </div>
      </Form>
      <div class="actions">
        <ButtonSolid
          :text="$t('common.close')"
          color="gray"
          @click="close"
        />
        <ButtonSolid
          submit
          form="create-role-form"
          :text="$t('common.create')"
          color="blue"
          name="role-create"
          :is-loading="isRoleCreating"
        />
      </div>
    </template>
  </Popup>
  <Popup ref="editRolePopup" class="edit-role-popup">
    <template #content="{ close }">
      <Header
        :icon="rolesIcon"
        icon-color="blue"
        :title="$t('roles.list.popups.edit.title')"
        :description="$t('roles.list.popups.edit.description')"
        size="large"
        :icon-filled="true"
      />
      <Form
        id="edit-role-form"
        ref="editRoleForm"
        class="form"
        :on-submit="() => editRoleForm?.validate() && handleEditRole(close)"
      >
        <FormInput
          v-model="editRoleName"
          :validationName="$t('roles.list.popups.name.label')"
          :label="$t('roles.list.popups.name.label')"
          :placeholder="$t('roles.list.popups.name.placeholder')"
          name="role-name"
          :required="false"
        />
        <div class="permissions">
          <div
            v-for="group in permissionGroups"
            :key="group.label"
            class="group"
          >
            <span class="title" @click="toggleGroup(group, editSelectedPermissions)">{{ group.label }}</span>
            <FormCheckbox
              v-for="permission in group.permissions"
              :key="permission.value"
              :label="permission.label"
              :model-value="editSelectedPermissions.includes(permission.value)"
              @update:model-value="togglePermission(editSelectedPermissions, permission.value, $event)"
            />
          </div>
        </div>
      </Form>
      <div class="actions">
        <ButtonSolid
          :text="$t('common.close')"
          color="gray"
          @click="close"
        />
        <ButtonSolid
          submit
          form="edit-role-form"
          :text="$t('common.save')"
          color="blue"
          name="role-update"
          :is-loading="isRoleEditing"
        />
      </div>
    </template>
  </Popup>
  <PopupConfirm ref="confirmPopup"/>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { computed, inject, onMounted, onUnmounted, ref } from "vue"
import { useNotification } from "@kyvg/vue3-notification"

import { useTableStore, useUserStore } from "@/stores"
import { LOCALE_HELPER_KEY, HTTP_ROLES_API_SERVICE_KEY } from "@/constants"
import { PermissionEnum } from "@/types"
import type { BlockHeaderSize, Color, PermissionGroup, RolesPageRequest, RolesPageEntity, TableColumn, EntityTableRow } from "@/types"
import { getErrorMessage, getErrorStatus } from "@/helpers"

import Block from "@/components/ui/Block.vue"
import Header from "@/components/ui/Header.vue"
import Popup from "@/components/ui/Popup.vue"
import FormInput from "@/components/ui/forms/FormInput.vue"
import FormCheckbox from "@/components/ui/forms/FormCheckbox.vue"
import ButtonGhost from "@/components/ui/buttons/ButtonGhost.vue"
import ButtonSolid from "@/components/ui/buttons/ButtonSolid.vue"
import Table from "@/components/ui/tables/Table.vue"
import TablePagination from "@/components/ui/tables/TablePagination.vue"
import TableCounter from "@/components/ui/tables/TableCounter.vue"
import TableSearch from "@/components/ui/tables/TableSearch.vue"
import Form from "@/components/ui/forms/Form.vue"
import PopupConfirm from "@/components/widgets/popups/PopupConfirm.vue"

import rolesIcon from "@/assets/images/svg/roles.svg?raw"
import trashIcon from "@/assets/images/svg/trash.svg?raw"
import editIcon from "@/assets/images/svg/edit.svg?raw"

withDefaults(defineProps<{
  icon?: string
  iconColor?: Color
  title?: string
  description?: string
  size?: BlockHeaderSize
  filled?: boolean
}>(), {
  icon: rolesIcon,
  iconColor: "blue",
  size: "large",
  filled: true
})

const localeHelper = inject(LOCALE_HELPER_KEY)!
const httpRolesApiService = inject(HTTP_ROLES_API_SERVICE_KEY)!
const tableStore = useTableStore()
const userStore = useUserStore()
const { notify } = useNotification()
const { t } = useI18n()

const pageData = ref<RolesPageEntity | null>(null)
const tableStoreId = "roles"

const createRoleForm = ref<InstanceType<typeof Form> | null>(null)
const createRolePopup = ref<InstanceType<typeof Popup> | null>(null)
const roleName = ref<string>("")
const selectedPermissions = ref<PermissionEnum[]>([])
const isRoleCreating = ref<boolean>(false)

const editRoleForm = ref<InstanceType<typeof Form> | null>(null)
const editRolePopup = ref<InstanceType<typeof Popup> | null>(null)
const editRoleId = ref<number | null>(null)
const editRoleName = ref<string>("")
const editSelectedPermissions = ref<PermissionEnum[]>([])
const isRoleEditing = ref<boolean>(false)

const confirmPopup = ref<InstanceType<typeof PopupConfirm> | null>(null)

/**
 * Lists all permissions in the groups of the role form.
 *
 * @returns Groups with translated names.
 */
const permissionGroups = computed((): PermissionGroup[] => [
  {
    label: t("roles.list.permissions.groups.dashboard"),
    permissions: [
      { value: PermissionEnum.DASHBOARD_VIEW, label: t("roles.list.permissions.dashboard.view") },
      { value: PermissionEnum.DASHBOARD_CPU_VIEW, label: t("roles.list.permissions.dashboard.cpuView") },
      { value: PermissionEnum.DASHBOARD_RAM_VIEW, label: t("roles.list.permissions.dashboard.ramView") },
      { value: PermissionEnum.DASHBOARD_DISK_VIEW, label: t("roles.list.permissions.dashboard.diskView") },
      { value: PermissionEnum.DASHBOARD_LOGS_VIEW, label: t("roles.list.permissions.dashboard.logsView") }
    ]
  },
  {
    label: t("roles.list.permissions.groups.servers"),
    permissions: [
      { value: PermissionEnum.SERVERS_VIEW, label: t("roles.list.permissions.servers.view") },
      { value: PermissionEnum.SERVERS_CREATE, label: t("roles.list.permissions.servers.create") },
      { value: PermissionEnum.SERVERS_DELETE, label: t("roles.list.permissions.servers.delete") }
    ]
  },
  {
    label: t("roles.list.permissions.groups.server"),
    permissions: [
      { value: PermissionEnum.SERVER_VIEW, label: t("roles.list.permissions.server.view") },
      { value: PermissionEnum.SERVER_UPDATE, label: t("roles.list.permissions.server.update") },
      { value: PermissionEnum.SERVER_START, label: t("roles.list.permissions.server.start") },
      { value: PermissionEnum.SERVER_STOP, label: t("roles.list.permissions.server.stop") },
      { value: PermissionEnum.SERVER_CPU_VIEW, label: t("roles.list.permissions.server.cpuView") },
      { value: PermissionEnum.SERVER_RAM_VIEW, label: t("roles.list.permissions.server.ramView") },
      { value: PermissionEnum.SERVER_LOGS_VIEW, label: t("roles.list.permissions.server.logsView") },
      { value: PermissionEnum.SERVER_CONSOLE_EXECUTE, label: t("roles.list.permissions.server.consoleExecute") }
    ]
  },
  {
    label: t("roles.list.permissions.groups.serverFiles"),
    permissions: [
      { value: PermissionEnum.SERVER_FILES_VIEW, label: t("roles.list.permissions.server.files.view") },
      { value: PermissionEnum.SERVER_FILES_CREATE, label: t("roles.list.permissions.server.files.create") },
      { value: PermissionEnum.SERVER_FILES_UPDATE, label: t("roles.list.permissions.server.files.update") },
      { value: PermissionEnum.SERVER_FILES_DELETE, label: t("roles.list.permissions.server.files.delete") },
      { value: PermissionEnum.SERVER_FILES_UPLOAD, label: t("roles.list.permissions.server.files.upload") },
      { value: PermissionEnum.SERVER_FILES_DOWNLOAD, label: t("roles.list.permissions.server.files.download") },
      { value: PermissionEnum.SERVER_FILES_EXTRACT, label: t("roles.list.permissions.server.files.extract") }
    ]
  },
  {
    label: t("roles.list.permissions.groups.serverSettings"),
    permissions: [
      { value: PermissionEnum.SERVER_SETTINGS_VIEW, label: t("roles.list.permissions.server.settings.view") },
      { value: PermissionEnum.SERVER_SETTINGS_UPDATE, label: t("roles.list.permissions.server.settings.update") }
    ]
  },
  {
    label: t("roles.list.permissions.groups.users"),
    permissions: [
      { value: PermissionEnum.USERS_VIEW, label: t("roles.list.permissions.users.view") },
      { value: PermissionEnum.USERS_CREATE, label: t("roles.list.permissions.users.create") },
      { value: PermissionEnum.USERS_UPDATE, label: t("roles.list.permissions.users.update") },
      { value: PermissionEnum.USERS_DELETE, label: t("roles.list.permissions.users.delete") }
    ]
  },
  {
    label: t("roles.list.permissions.groups.roles"),
    permissions: [
      { value: PermissionEnum.ROLES_VIEW, label: t("roles.list.permissions.roles.view") },
      { value: PermissionEnum.ROLES_CREATE, label: t("roles.list.permissions.roles.create") },
      { value: PermissionEnum.ROLES_UPDATE, label: t("roles.list.permissions.roles.update") },
      { value: PermissionEnum.ROLES_DELETE, label: t("roles.list.permissions.roles.delete") }
    ]
  },
  {
    label: t("roles.list.permissions.groups.games"),
    permissions: [
      { value: PermissionEnum.GAMES_VIEW, label: t("roles.list.permissions.games.view") }
    ]
  },
  {
    label: t("roles.list.permissions.groups.settings"),
    permissions: [
      { value: PermissionEnum.SETTINGS_CACHE_CLEAR, label: t("roles.list.permissions.settings.cache.clear") },
      { value: PermissionEnum.SETTINGS_CONTAINERS_CLEAR, label: t("roles.list.permissions.settings.containers.clear") }
    ]
  }
])

const columns: TableColumn<EntityTableRow>[] = [
  {
    field: "name",
    type: "text",
    params: {
      label: {
        value: t("roles.list.columns.name"),
        highlighted: true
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
        value: t("roles.list.columns.createdAt"),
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
 * Loads a page of roles with the page, search and sorting of {@link useTableStore}.
 */
async function fetchRoles(): Promise<void> {
  const sort = tableStore.getSort(tableStoreId)
  const page = tableStore.getPage(tableStoreId)
  const search = tableStore.getSearch(tableStoreId)

  try {
    pageData.value = await httpRolesApiService.getPage({
      page: page,
      search: search || undefined,
      sort_field: sort?.field as RolesPageRequest["sort_field"],
      sort_direction: sort?.direction
    })
  } catch (error: unknown) {
    // The last page disappears when all its rows are deleted.
    if (getErrorStatus(error) === 404 && page > 1) {
      tableStore.setPage(tableStoreId, page - 1)
      return fetchRoles()
    }

    notify({
      type: "error",
      text: getErrorMessage(error, t("roles.list.fetch.error"))
    })
    pageData.value = null
  }
}

/**
 * Opens another page of the table.
 *
 * @param page - Page number, starts at 1.
 */
function handlePageChange(page: number): void {
  tableStore.setPage(tableStoreId, page)
  fetchRoles()
}

/**
 * Loads the rows again. {@link Table} has already put the new sorting into the store.
 */
function handleSortChange(): void {
  fetchRoles()
}

/**
 * Loads the rows again from the first page, the current one may not exist in the found rows.
 */
function handleSearchChange(): void {
  tableStore.setPage(tableStoreId, 1)
  fetchRoles()
}

/**
 * Adds or removes a permission.
 *
 * @param permissions - Permissions of the form, changed in place.
 * @param value - Permission.
 * @param checked - `true` to add it.
 */
function togglePermission(permissions: PermissionEnum[], value: PermissionEnum, checked: boolean): void {
  if (checked) {
    permissions.push(value)
  } else {
    permissions.splice(permissions.indexOf(value), 1)
  }
}

/**
 * Selects all permissions of a group, or removes them if all are selected.
 *
 * @param group - Group from {@link permissionGroups}.
 * @param permissions - Permissions of the form, changed in place.
 */
function toggleGroup(group: PermissionGroup, permissions: PermissionEnum[]): void {
  const allSelected = group.permissions.every(permission => permissions.includes(permission.value))
  const values = group.permissions.map(permission => permission.value)

  if (allSelected) {
    values.forEach(value => permissions.splice(permissions.indexOf(value), 1))
  } else {
    values.filter(value => !permissions.includes(value)).forEach(value => permissions.push(value))
  }
}

/**
 * Asks before deleting a role.
 *
 * @param roleId - ID of the role.
 */
function handleDeleteRole(roleId: number): void {
  confirmPopup.value?.open(async () => await deleteRole(roleId))
}

/**
 * Deletes a role, see {@link IHttpRolesApiService.deleteOne}.
 *
 * @param roleId - ID of the role.
 */
async function deleteRole(roleId: number): Promise<void> {
  try {
    await httpRolesApiService.deleteOne(roleId)

    notify({
      type: "success",
      text: t("roles.list.delete.success")
    })

    tableStore.removeSelected(tableStoreId, [roleId])
    fetchRoles()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("roles.list.delete.error"))
    })
  }
}

/**
 * Asks before deleting the selected roles.
 */
function handleDeleteSelected(): void {
  confirmPopup.value?.open(async () => await deleteSelected())
}

/**
 * Deletes the selected roles of all pages in one request.
 */
async function deleteSelected(): Promise<void> {
  const selected = [...tableStore.getSelected(tableStoreId)] as number[]

  try {
    await httpRolesApiService.deleteMany(selected)

    notify({
      type: "success",
      text: t("roles.list.deleteSelected.success")
    })

    tableStore.clearSelected(tableStoreId)
    fetchRoles()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("roles.list.deleteSelected.error"))
    })
  }
}

/**
 * Empties the form after the creation. Closing the popup does not empty it, the typed values stay.
 */
function resetCreateRoleForm(): void {
  roleName.value = ""
  selectedPermissions.value = []
}

/**
 * Empties the form after saving.
 */
function resetEditRoleForm(): void {
  editRoleId.value = null
  editRoleName.value = ""
  editSelectedPermissions.value = []
}

/**
 * Creates a role from the form and loads the table again.
 *
 * @param close - Closes the popup, called only on success.
 */
async function handleCreateRole(close: () => void): Promise<void> {
  if (isRoleCreating.value) return

  isRoleCreating.value = true

  try {
    await httpRolesApiService.createOne({
      name: roleName.value,
      permissions: selectedPermissions.value
    })
    notify({
      type: "success",
      text: t("roles.list.create.success")
    })
    close()
    resetCreateRoleForm()
    fetchRoles()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("roles.list.create.error"))
    })
  } finally {
    isRoleCreating.value = false
  }
}

/**
 * Saves the changed role and loads the table again.
 *
 * @param close - Closes the popup, called only on success.
 */
async function handleEditRole(close: () => void): Promise<void> {
  if (isRoleEditing.value || !editRoleId.value) return

  isRoleEditing.value = true

  try {
    const updated = await httpRolesApiService.updateOne(editRoleId.value, {
      name: editRoleName.value || undefined,
      permissions: editSelectedPermissions.value
    })
    notify({
      type: "success",
      text: t("roles.list.update.success")
    })

    if (userStore.user?.role.id === editRoleId.value) {
      userStore.setUserRole(updated)
    }

    close()
    resetEditRoleForm()
    fetchRoles()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("roles.list.update.error"))
    })
  } finally {
    isRoleEditing.value = false
  }
}

/**
 * Opens the form for a new role.
 */
function openCreateRole(): void {
  createRolePopup.value?.open()
}

/**
 * Opens the form and loads the current values, the row may be out of date.
 *
 * @param roleId - ID of the role.
 */
async function openEditRole(roleId: number): Promise<void> {
  try {
    const role = await httpRolesApiService.getOne(roleId)

    editRoleId.value = role.id
    editRoleName.value = role.name
    editSelectedPermissions.value = [...role.permissions]

    editRolePopup.value?.open()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("roles.list.role.fetch.error"))
    })
  }
}

/**
 * Turns the roles into rows with formatted dates.
 *
 * @returns Rows for {@link Table}.
 */
const rows = computed((): Array<EntityTableRow> =>
  pageData.value?.roles.map(role => ({
    id: role.id,
    name: role.name,
    created_at: localeHelper.formatDateTime(role.created_at)
  })) ?? [])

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
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.ROLES_VIEW}.
 */
const hasRolesViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.ROLES_VIEW)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.ROLES_CREATE}.
 */
const hasRolesCreateAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.ROLES_CREATE)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.ROLES_UPDATE}.
 */
const hasRolesUpdateAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.ROLES_UPDATE)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.ROLES_DELETE}.
 */
const hasRolesDeleteAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.ROLES_DELETE)
)

onMounted(() => {
  if (hasRolesViewAccess.value) {
    fetchRoles()
  }
})

onUnmounted(() => {
  tableStore.clear(tableStoreId)
})
</script>

<style scoped lang="scss">
.roles {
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
  .roles {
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
.create-role-popup,
.edit-role-popup {
  .form {
    .permissions {
      display: flex;
      flex-direction: column;
      gap: $space-xl;

      .group {
        display: flex;
        flex-direction: column;
        gap: $space-md;

        .title {
          font-size: $font-md;
          font-weight: 600;
          color: var(--color-description);
          cursor: pointer;
          user-select: none;
          transition: color 0.3s ease;

          &:hover {
            color: var(--color-title);
          }
        }
      }
    }
  }

  .actions {
    width: 100%;
    display: flex;
    justify-content: space-between;
    gap: $space-xl;
  }
}

@media (max-width: 768px) {
  .create-role-popup,
  .edit-role-popup {
    .form {
      .permissions {
        gap: $space-lg;

        .group {
          .title {
            font-size: $font-sm;
          }
        }
      }
    }

    .actions {
      gap: $space-md;
    }
  }
}
</style>