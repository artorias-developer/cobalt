<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <Block class="users">
    <div class="heading">
      <Header
        :icon="icon"
        :icon-color="iconColor"
        :title="title ?? $t('users.list.title')"
        :description="description ?? $t('users.list.description')"
        :size="size"
        :icon-filled="filled"
      />
      <TableSearch
        :table-id="tableStoreId"
        @search-change="handleSearchChange"
      />
    </div>
    <Table
      :access-denied="!hasUsersViewAccess"
      :table-id="tableStoreId"
      :columns="columns"
      :rows="rows"
      :with-actions="true"
      @sort-change="handleSortChange"
    >
      <template #tableRowActions="{ row }">
        <ButtonGhost
          v-if="hasUsersUpdateAccess"
          :icon="editIcon"
          base-color="gray"
          hover-color="gray"
          :filled="true"
          align="center"
          name="user-edit-popup"
          @click="openEditUser(row.id)"
        />
        <ButtonGhost
          v-if="hasUsersDeleteAccess"
          :icon="trashIcon"
          base-color="red"
          hover-color="red"
          :filled="true"
          align="center"
          name="user-delete-popup"
          @click="handleDeleteUser(row.id)"
        />
      </template>
      <template #footerActions>
        <ButtonSolid
          v-if="hasUsersCreateAccess"
          :text="$t('common.create')"
          color="blue"
          name="user-create-popup"
          @click="openCreateUser"
        />
        <ButtonSolid
          v-if="hasSelected && hasUsersDeleteAccess"
          :text="$t('common.delete')"
          color="gray"
          name="users-delete-popup"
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
  <Popup ref="createUserPopup" class="create-user-popup">
    <template #content="{ close }">
      <Header
        :icon="usersIcon"
        icon-color="blue"
        :title="$t('users.list.popups.create.title')"
        :description="$t('users.list.popups.create.description')"
        size="large"
        :icon-filled="true"
      />
      <Form
        id="create-user-form"
        ref="createUserForm"
        class="form"
        :on-submit="() => createUserForm?.validate() && handleCreateUser(close)"
      >
        <FormInput
          v-model="userLogin"
          :validationName="$t('users.list.popups.login.label')"
          :label="$t('users.list.popups.login.label')"
          :placeholder="$t('users.list.popups.login.placeholder')"
          name="user-login"
          :required="true"
        />
        <FormInput
          v-model="userPassword"
          :validationName="$t('users.list.popups.password.label')"
          :label="$t('users.list.popups.password.label')"
          :placeholder="$t('users.list.popups.create.password.placeholder')"
          name="user-password"
          :required="true"
          type="password"
        />
        <FormSelect
          v-model="selectedRole"
          :options="roleOptions"
          :validationName="$t('users.list.popups.role.label')"
          :label="$t('users.list.popups.role.label')"
          :placeholder="$t('users.list.popups.role.placeholder')"
          name="user-role"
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
          form="create-user-form"
          :text="$t('common.create')"
          color="blue"
          name="user-create"
          :is-loading="isUserCreating"
        />
      </div>
    </template>
  </Popup>
  <Popup ref="editUserPopup" class="edit-user-popup">
    <template #content="{ close }">
      <Header
        :icon="usersIcon"
        icon-color="blue"
        :title="$t('users.list.popups.edit.title')"
        :description="$t('users.list.popups.edit.description')"
        size="large"
        :icon-filled="true"
      />
      <Form
        id="edit-user-form"
        ref="editUserForm"
        class="form"
        :on-submit="() => editUserForm?.validate() && handleEditUser(close)"
      >
        <FormInput
          v-model="editUserLogin"
          :validationName="$t('users.list.popups.login.label')"
          :label="$t('users.list.popups.login.label')"
          :placeholder="$t('users.list.popups.login.placeholder')"
          name="user-login"
          :required="false"
        />
        <FormInput
          v-model="editUserPassword"
          :validationName="$t('users.list.popups.password.label')"
          :label="$t('users.list.popups.password.label')"
          :placeholder="$t('users.list.popups.edit.password.placeholder')"
          name="user-password"
          :required="false"
          type="password"
        />
        <FormSelect
          v-model="editSelectedRole"
          :options="roleOptions"
          :validationName="$t('users.list.popups.role.label')"
          :label="$t('users.list.popups.role.label')"
          :placeholder="$t('users.list.popups.role.placeholder')"
          name="user-role"
          :required="false"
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
          form="edit-user-form"
          :text="$t('common.save')"
          color="blue"
          name="user-update"
          :is-loading="isUserEditing"
        />
      </div>
    </template>
  </Popup>
  <PopupConfirm ref="confirmPopup"/>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { ref, computed, inject, onMounted, onUnmounted } from "vue"
import { useNotification } from "@kyvg/vue3-notification"

import { useTableStore, useUserStore } from "@/stores"
import { LOCALE_HELPER_KEY, HTTP_USERS_API_SERVICE_KEY, HTTP_ROLES_API_SERVICE_KEY } from "@/constants"
import { PermissionEnum } from "@/types"
import type {
  UsersPageEntity,
  RoleEntity,
  Color,
  BlockHeaderSize,
  TableColumn,
  EntityTableRow,
  UsersPageRequest,
  SelectOption
} from "@/types"
import { getErrorMessage, getErrorStatus } from "@/helpers"

import Block from "@/components/ui/Block.vue"
import Header from "@/components/ui/Header.vue"
import Popup from "@/components/ui/Popup.vue"
import FormInput from "@/components/ui/forms/FormInput.vue"
import FormSelect from "@/components/ui/forms/FormSelect.vue"
import ButtonGhost from "@/components/ui/buttons/ButtonGhost.vue"
import ButtonSolid from "@/components/ui/buttons/ButtonSolid.vue"
import Table from "@/components/ui/tables/Table.vue"
import TablePagination from "@/components/ui/tables/TablePagination.vue"
import TableCounter from "@/components/ui/tables/TableCounter.vue"
import TableSearch from "@/components/ui/tables/TableSearch.vue"
import Form from "@/components/ui/forms/Form.vue"
import PopupConfirm from "@/components/widgets/popups/PopupConfirm.vue"

import usersIcon from "@/assets/images/svg/users.svg?raw"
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
  icon: usersIcon,
  iconColor: "blue",
  size: "large",
  filled: true
})

const localeHelper = inject(LOCALE_HELPER_KEY)!
const httpUsersApiService = inject(HTTP_USERS_API_SERVICE_KEY)!
const httpRolesApiService = inject(HTTP_ROLES_API_SERVICE_KEY)!
const tableStore = useTableStore()
const userStore = useUserStore()
const { notify } = useNotification()
const { t } = useI18n()

const pageData = ref<UsersPageEntity | null>(null)
const roles = ref<RoleEntity[]>([])
const tableStoreId = "users"

const createUserForm = ref<InstanceType<typeof Form> | null>(null)
const createUserPopup = ref<InstanceType<typeof Popup> | null>(null)
const userLogin = ref<string>("")
const userPassword = ref<string>("")
const selectedRole = ref<number | undefined>(undefined)
const isUserCreating = ref<boolean>(false)

const editUserForm = ref<InstanceType<typeof Form> | null>(null)
const editUserPopup = ref<InstanceType<typeof Popup> | null>(null)
const editUserId = ref<number | null>(null)
const editUserLogin = ref<string>("")
const editUserPassword = ref<string>("")
const editSelectedRole = ref<number | undefined>(undefined)
const isUserEditing = ref<boolean>(false)

const confirmPopup = ref<InstanceType<typeof PopupConfirm> | null>(null)

const columns: TableColumn<EntityTableRow>[] = [
  {
    field: "login",
    type: "text",
    params: {
      label: {
        value: t("users.list.columns.login"),
        highlighted: true
      },
      sorting: {
        sortable: true,
        default: false,
        field: "login"
      }
    }
  },
  {
    field: "role",
    type: "tag",
    params: {
      label: {
        value: t("users.list.columns.role")
      },
      sorting: {
        sortable: true,
        default: false,
        field: "role_id"
      },
      color: "green"
    }
  },
  {
    field: "created_at",
    type: "text",
    params: {
      label: {
        value: t("users.list.columns.createdAt"),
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
 * Loads a page of users with the page, search and sorting of {@link useTableStore}.
 */
async function fetchUsers(): Promise<void> {
  const sort = tableStore.getSort(tableStoreId)
  const page = tableStore.getPage(tableStoreId)
  const search = tableStore.getSearch(tableStoreId)

  try {
    pageData.value = await httpUsersApiService.getPage({
      page: page,
      search: search || undefined,
      sort_field: sort?.field as UsersPageRequest["sort_field"],
      sort_direction: sort?.direction
    })
  } catch (error: unknown) {
    // The last page disappears when all its rows are deleted.
    if (getErrorStatus(error) === 404 && page > 1) {
      tableStore.setPage(tableStoreId, page - 1)
      return fetchUsers()
    }

    notify({
      type: "error",
      text: getErrorMessage(error, t("users.list.fetch.error"))
    })
    pageData.value = null
  }
}

/**
 * Loads the roles for the form.
 */
async function fetchRoles(): Promise<void> {
  try {
    let currentPage = 1
    let totalPages = 1
    const allRoles: RoleEntity[] = []

    do {
      const page = await httpRolesApiService.getPage({
        page: currentPage,
        limit: 100
      })

      allRoles.push(...page.roles)
      totalPages = page.pages
      currentPage++
    } while (currentPage <= totalPages)

    roles.value = allRoles
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("users.list.roles.fetch.error"))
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
  fetchUsers()
}

/**
 * Loads the rows again. {@link Table} has already put the new sorting into the store.
 */
function handleSortChange(): void {
  fetchUsers()
}

/**
 * Loads the rows again from the first page, the current one may not exist in the found rows.
 */
function handleSearchChange(): void {
  tableStore.setPage(tableStoreId, 1)
  fetchUsers()
}

/**
 * Asks before deleting a user.
 *
 * @param userId - ID of the user.
 */
function handleDeleteUser(userId: number): void {
  confirmPopup.value?.open(async () => await deleteUser(userId))
}

/**
 * Deletes a user, see {@link IHttpUsersApiService.deleteOne}.
 *
 * @param userId - ID of the user.
 */
async function deleteUser(userId: number): Promise<void> {
  try {
    await httpUsersApiService.deleteOne(userId)

    notify({
      type: "success",
      text: t("users.list.delete.success")
    })

    tableStore.removeSelected(tableStoreId, [userId])
    fetchUsers()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("users.list.delete.error"))
    })
  }
}

/**
 * Asks before deleting the selected users.
 */
function handleDeleteSelected(): void {
  confirmPopup.value?.open(async () => await deleteSelected())
}

/**
 * Deletes the selected users of all pages in one request.
 */
async function deleteSelected(): Promise<void> {
  const selected = [...tableStore.getSelected(tableStoreId)] as number[]

  try {
    await httpUsersApiService.deleteMany(selected)

    notify({
      type: "success",
      text: t("users.list.deleteSelected.success")
    })

    tableStore.clearSelected(tableStoreId)
    fetchUsers()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("users.list.deleteSelected.error"))
    })
  }
}

/**
 * Empties the form after the creation. Closing the popup does not empty it, the typed values stay.
 */
function resetCreateUserForm(): void {
  userLogin.value = ""
  userPassword.value = ""
  selectedRole.value = undefined
}

/**
 * Empties the form after saving.
 */
function resetEditUserForm(): void {
  editUserId.value = null
  editUserLogin.value = ""
  editUserPassword.value = ""
  editSelectedRole.value = undefined
}

/**
 * Creates a user from the form and loads the table again.
 *
 * @param close - Closes the popup, called only on success.
 */
async function handleCreateUser(close: () => void): Promise<void> {
  if (isUserCreating.value) return

  isUserCreating.value = true

  try {
    await httpUsersApiService.createOne({
      login: userLogin.value,
      password: userPassword.value,
      role_id: selectedRole.value as number
    })
    notify({
      type: "success",
      text: t("users.list.create.success")
    })
    close()
    resetCreateUserForm()
    fetchUsers()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("users.list.create.error"))
    })
  } finally {
    isUserCreating.value = false
  }
}

/**
 * Saves the changed user and loads the table again.
 *
 * @param close - Closes the popup, called only on success.
 */
async function handleEditUser(close: () => void): Promise<void> {
  if (isUserEditing.value || !editUserId.value) return

  isUserEditing.value = true

  try {
    const updated = await httpUsersApiService.updateOne(editUserId.value, {
      login: editUserLogin.value || undefined,
      password: editUserPassword.value || undefined,
      role_id: editSelectedRole.value
    })
    notify({
      type: "success",
      text: t("users.list.update.success")
    })

    if (userStore.user?.id === editUserId.value) {
      userStore.updateUser(updated)
    }

    close()
    resetEditUserForm()
    fetchUsers()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("users.list.update.error"))
    })
  } finally {
    isUserEditing.value = false
  }
}

/**
 * Opens the form for a new user.
 */
function openCreateUser(): void {
  createUserPopup.value?.open()
}

/**
 * Opens the form and loads the current values, the row may be out of date.
 *
 * @param userId - ID of the user.
 */
async function openEditUser(userId: number): Promise<void> {
  try {
    const user = await httpUsersApiService.getOne(userId)

    editUserId.value = user.id
    editUserLogin.value = user.login
    editUserPassword.value = ""
    editSelectedRole.value = user.role.id

    editUserPopup.value?.open()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("users.list.user.fetch.error"))
    })
  }
}

/**
 * Turns the users into rows with formatted dates.
 *
 * @returns Rows for {@link Table}.
 */
const rows = computed((): Array<EntityTableRow> =>
  pageData.value?.users.map(user => ({
    id: user.id,
    login: user.login,
    role: user.role.name,
    created_at: localeHelper.formatDateTime(user.created_at)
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
 * Maps roles to select options.
 *
 * @returns List of select options derived from the roles list.
 */
const roleOptions = computed((): SelectOption[] =>
  roles.value.map(role => ({
    value: role.id,
    label: role.name
  }))
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.USERS_VIEW}.
 */
const hasUsersViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.USERS_VIEW)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.USERS_CREATE}.
 */
const hasUsersCreateAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.USERS_CREATE)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.USERS_UPDATE}.
 */
const hasUsersUpdateAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.USERS_UPDATE)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.USERS_DELETE}.
 */
const hasUsersDeleteAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.USERS_DELETE)
)

onMounted(() => {
  if (hasUsersViewAccess.value) {
    fetchUsers()
  }
  
  if (hasUsersCreateAccess.value || hasUsersUpdateAccess.value) {
    fetchRoles()
  }
})

onUnmounted(() => {
  tableStore.clear(tableStoreId)
})
</script>

<style scoped lang="scss">
.users {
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
  .users {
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
.create-user-popup,
.edit-user-popup {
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

@media (max-width: 768px) {
  .create-user-popup,
  .edit-user-popup {
    .actions {
      gap: $space-md;
    }
  }
}
</style>