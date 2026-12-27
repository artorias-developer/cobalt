<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <Block class="files">
    <div class="heading">
      <Header
        :icon="icon"
        :icon-color="iconColor"
        :title="title ?? $t('servers.server.files.title')"
        :description="description ?? $t('servers.server.files.description')"
        :size="size"
        :icon-filled="filled"
      />
      <TableSearch
        v-if="mode !== 'empty'"
        :table-id="tableStoreId"
        @search-change="handleSearchChange"
      />
    </div>
    <Message
      v-if="mode === 'empty'"
      :icon="listIcon"
      :text="$t('common.noData')"
    />
    <template v-else>
      <template v-if="!isFileEditing">
        <Table
          :access-denied="!hasServerFilesViewAccess"
          :loading="isFilesLoading"
          :table-id="tableStoreId"
          :columns="columns"
          :rows="rows"
          :with-actions="true"
          @sort-change="handleSortChange"
        >
          <template #tableRowActions="{ row }">
            <ButtonActions
              v-if="row.id !== '__back__'"
              :items="actionsMenuItems(row)"
            />
          </template>
          <template #footerActions>
            <template v-if="hasSelected">
              <ButtonSolid
                v-if="hasServerFilesDownloadAccess"
                :text="$t('common.download')"
                color="gray"
                name="files-download"
                :is-loading="isFilesDownloading"
                @click="handleDownloadSelected"
              />
              <ButtonSolid
                v-if="hasServerFilesCreateAccess"
                :text="$t('common.duplicate')"
                color="gray"
                name="files-duplicate"
                :is-loading="isFilesDuplicating"
                @click="handleDuplicateSelected"
              />
              <ButtonSolid
                v-if="hasServerFilesUpdateAccess"
                :text="$t('common.move')"
                color="gray"
                name="files-move-popup"
                @click="openMovePopup(selectedPaths)"
              />
              <ButtonSolid
                v-if="hasServerFilesDeleteAccess"
                :text="$t('common.delete')"
                color="gray"
                name="files-delete-popup"
                :is-loading="isFilesDeleting"
                @click="handleDeleteSelected"
              />
            </template>
            <template v-else>
              <ButtonSolid
                v-if="hasServerFilesCreateAccess"
                :text="$t('common.create')"
                color="gray"
                name="file-create-popup"
                @click="openCreatePopup"
              />
              <ButtonSolid
                v-if="hasServerFilesUploadAccess"
                :text="$t('common.upload')"
                color="gray"
                name="file-upload-popup"
                @click="openUploadPopup"
              />
              <ButtonSolid
                v-if="hasServerFilesViewAccess"
                :text="$t('common.reload')"
                color="gray"
                name="file-reload-popup"
                :is-loading="isFilesReloading"
                @click="handleReload"
              />
            </template>
          </template>
          <template #footerCounter>
            <EditorCounter
              :files="listData?.total_files ?? 0"
              :folders="listData?.total_directories ?? 0"
            />
          </template>
        </Table>
      </template>
      <div v-else class="editor">
        <div class="header">
          <span class="filename">{{ openedFile?.name }}</span>
        </div>
        <Editor
          ref="fileEditorRef"
          :model-value="openedFile?.content ?? ''"
          :language="getEditorLanguage(openedFile?.name ?? '')"
          @update:model-value="editedContent = $event"
        />
        <div class="footer">
          <ButtonSolid
            v-if="hasServerFilesUpdateAccess"
            :text="$t('common.save')"
            color="gray"
            name="file-save"
            :is-loading="isFileSaving"
            @click="handleSaveContent"
          />
          <ButtonSolid
            :text="$t('common.close')"
            color="gray"
            name="file-close"
            @click="handleCloseEditor"
          />
        </div>
      </div>
    </template>
  </Block>
  <Popup ref="createFilePopup" class="create-file-popup">
    <template #content="{ close }">
      <Header
        :icon="filesIcon"
        icon-color="blue"
        :title="$t('servers.server.files.popups.create.title')"
        :description="$t('servers.server.files.popups.create.description')"
        size="large"
        :icon-filled="true"
      />
      <Form
        id="create-file-form"
        ref="createFileForm"
        class="form"
        :on-submit="() => createFileForm?.validate() && handleCreate(close)"
      >
        <FormInput
          v-model="createFileName"
          :validationName="$t('servers.server.files.popups.create.name.label')"
          :label="$t('servers.server.files.popups.create.name.label')"
          :placeholder="$t('servers.server.files.popups.create.name.placeholder')"
          name="file-name"
          :required="true"
        />
        <FormSelect
          v-model="createFileType"
          :options="createTypeOptions"
          :validationName="$t('servers.server.files.popups.create.type.label')"
          :label="$t('servers.server.files.popups.create.type.label')"
          :placeholder="$t('servers.server.files.popups.create.type.placeholder')"
          name="file-type"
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
          form="create-file-form"
          :text="$t('common.create')"
          color="blue"
          name="file-create"
          :is-loading="isFileCreating"
        />
      </div>
    </template>
  </Popup>
  <Popup ref="renameFilePopup" class="rename-file-popup">
    <template #content="{ close }">
      <Header
        :icon="editIcon"
        icon-color="blue"
        :title="$t('servers.server.files.popups.rename.title')"
        :description="$t('servers.server.files.popups.rename.description')"
        size="large"
        :icon-filled="true"
      />
      <Form
        id="rename-file-form"
        ref="renameFileForm"
        class="form"
        :on-submit="() => renameFileForm?.validate() && handleRename(close)"
      >
        <FormInput
          v-model="renameFileName"
          :validationName="$t('servers.server.files.popups.rename.name.label')"
          :label="$t('servers.server.files.popups.rename.name.label')"
          :placeholder="$t('servers.server.files.popups.rename.name.placeholder')"
          name="file-name"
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
          form="rename-file-form"
          :text="$t('servers.server.files.popups.rename.submit')"
          color="blue"
          name="file-rename"
          :is-loading="isFileRenaming"
        />
      </div>
    </template>
  </Popup>
  <Popup ref="moveFilesPopup" class="move-file-popup">
    <template #content="{ close }">
      <Header
        :icon="moveIcon"
        icon-color="blue"
        :title="$t('servers.server.files.popups.move.title')"
        :description="$t('servers.server.files.popups.move.description')"
        size="large"
        :icon-filled="true"
      />
      <Form
        id="move-files-form"
        ref="moveFilesForm"
        class="form"
        :on-submit="() => moveFilesForm?.validate() && handleMove(close)"
      >
        <FormInput
          v-model="moveFilesDestination"
          :validationName="$t('servers.server.files.popups.move.destination.label')"
          :label="$t('servers.server.files.popups.move.destination.label')"
          :placeholder="$t('servers.server.files.popups.move.destination.placeholder')"
          name="file-move-destination"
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
          form="move-files-form"
          :text="$t('common.move')"
          color="blue"
          name="file-move"
          :is-loading="isFilesMoving"
        />
      </div>
    </template>
  </Popup>
  <Popup
    ref="uploadFilesPopup"
    class="upload-file-popup"
    @before-close="handleUploadPopupBeforeClose"
  >
    <template #content="{ close }">
      <Header
        :icon="filesIcon"
        icon-color="blue"
        :title="$t('servers.server.files.popups.upload.title')"
        :description="$t('servers.server.files.popups.upload.description')"
        size="large"
        :icon-filled="true"
      />
      <Form
        id="upload-files-form"
        ref="uploadFilesForm"
        class="form"
        :on-submit="() => uploadFilesForm?.validate() && handleUpload(close)"
      >
        <FormFileUpload
          v-model="uploadFilesFiles"
          :validationName="$t('servers.server.files.popups.upload.label')"
          :upload-progress="uploadFilesProgress"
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
          form="upload-files-form"
          :text="$t('common.upload')"
          color="blue"
          :is-loading="isFilesUploading"
        />
      </div>
    </template>
  </Popup>
  <PopupConfirm ref="confirmPopup"/>
  <PopupConfirm
    ref="unsavedPopup"
    :title="$t('servers.server.files.popups.unsaved.title')"
    :message="$t('servers.server.files.popups.unsaved.message')"
  />
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { computed, inject, onMounted, onUnmounted, ref, shallowRef } from "vue"
import { onBeforeRouteLeave, onBeforeRouteUpdate, useRouter } from "vue-router"
import { useNotification } from "@kyvg/vue3-notification"
import type { RouteLocationNormalized } from "vue-router"

import { useTableStore, useUserStore } from "@/stores"
import { HTTP_FILES_API_SERVICE_KEY, LOCALE_HELPER_KEY } from "@/constants"
import { PermissionEnum, RouteEnum } from "@/types"
import type {
  FileContentEntity,
  FilesListEntity,
  ActionsMenuButton,
  BlockHeaderSize,
  Color,
  FileType,
  FileTypeEntry,
  SelectOption,
  FileTableRow,
  TableColumn,
  BlockMode
} from "@/types"
import { getErrorMessage } from "@/helpers"

import Block from "@/components/ui/Block.vue"
import Header from "@/components/ui/Header.vue"
import Popup from "@/components/ui/Popup.vue"
import FormInput from "@/components/ui/forms/FormInput.vue"
import FormSelect from "@/components/ui/forms/FormSelect.vue"
import FormFileUpload from "@/components/ui/forms/FormFileUpload.vue"
import ButtonSolid from "@/components/ui/buttons/ButtonSolid.vue"
import ButtonActions from "@/components/ui/buttons/ButtonActions.vue"
import Table from "@/components/ui/tables/Table.vue"
import TableSearch from "@/components/ui/tables/TableSearch.vue"
import Form from "@/components/ui/forms/Form.vue"
import EditorCounter from "@/components/ui/editors/EditorCounter.vue"
import Editor from "@/components/ui/editors/Editor.vue"
import Message from "@/components/ui/Message.vue"
import PopupConfirm from "@/components/widgets/popups/PopupConfirm.vue"

import filesIcon from "@/assets/images/svg/files.svg?raw"
import trashIcon from "@/assets/images/svg/trash.svg?raw"
import editIcon from "@/assets/images/svg/edit.svg?raw"
import moveIcon from "@/assets/images/svg/move.svg?raw"
import openIcon from "@/assets/images/svg/book.svg?raw"
import downloadIcon from "@/assets/images/svg/download.svg?raw"
import duplicateIcon from "@/assets/images/svg/copy.svg?raw"
import listIcon from "@/assets/images/svg/clipboard-blank.svg?raw"

import iconFolder from "@/assets/images/svg/files/folder.svg"
import iconDefault from "@/assets/images/svg/files/document.svg"
import iconJson from "@/assets/images/svg/files/json.svg"
import iconXml from "@/assets/images/svg/files/xml.svg"
import iconYaml from "@/assets/images/svg/files/yaml.svg"
import iconBash from "@/assets/images/svg/files/powershell.svg"
import iconLog from "@/assets/images/svg/files/log.svg"
import iconSettings from "@/assets/images/svg/files/settings.svg"
import iconZip from "@/assets/images/svg/files/zip.svg"
import iconDll from "@/assets/images/svg/files/dll.svg"
import iconExe from "@/assets/images/svg/files/exe.svg"
import iconImage from "@/assets/images/svg/files/image.svg"
import iconLua from "@/assets/images/svg/files/lua.svg"
import iconJar from "@/assets/images/svg/files/jar.svg"

const props = withDefaults(defineProps<{
  mode: BlockMode
  serverId?: number
  icon?: string
  iconColor?: Color
  title?: string
  description?: string
  size?: BlockHeaderSize
  filled?: boolean
}>(), {
  serverId: undefined,
  icon: filesIcon,
  iconColor: "blue",
  size: "large",
  filled: true,
})

const localeHelper = inject(LOCALE_HELPER_KEY)!
const httpFilesApiService = inject(HTTP_FILES_API_SERVICE_KEY)!
const tableStore = useTableStore()
const userStore = useUserStore()
const { notify } = useNotification()
const { t } = useI18n()
const router = useRouter()

const tableStoreId = "files"
const listData = ref<FilesListEntity | null>(null)
const currentPath = ref<string>("/")
const pathHistory = ref<string[]>([])
const listedDepth = ref<number>(0)

const isFileLoading = ref<boolean>(false)
const isFilesLoading = ref<boolean>(false)
const isFilesReloading = ref<boolean>(false)
const isFilesDownloading = ref<boolean>(false)
const isFilesDuplicating = ref<boolean>(false)
const isFilesDeleting = ref<boolean>(false)
const isFileExtracting = ref<boolean>(false)
const isFileEditing = ref<boolean>(false)
const isFileSaving = ref<boolean>(false)
const openedFile = ref<FileContentEntity | null>(null)
const editedContent = ref<string | null>(null)
const fileEditorRef = ref<InstanceType<typeof Editor> | null>(null)

const createFilePopup = ref<InstanceType<typeof Popup> | null>(null)
const createFileForm = ref<InstanceType<typeof Form> | null>(null)
const createFileName = ref<string>("")
const createFileType = ref<FileType>("file")
const isFileCreating = ref<boolean>(false)

const renameFilePopup = ref<InstanceType<typeof Popup> | null>(null)
const renameFileForm = ref<InstanceType<typeof Form> | null>(null)
const renameFileName = ref<string>("")
const renameFileTargetPath = ref<string>("")
const isFileRenaming = ref<boolean>(false)

const moveFilesPopup = ref<InstanceType<typeof Popup> | null>(null)
const moveFilesForm = ref<InstanceType<typeof Form> | null>(null)
const moveFilesDestination = ref<string>("")
const moveFilesPaths = ref<string[]>([])
const isFilesMoving = ref<boolean>(false)

const uploadFilesPopup = ref<InstanceType<typeof Popup> | null>(null)
const uploadFilesForm = ref<InstanceType<typeof Form> | null>(null)
const uploadFilesFiles = shallowRef<File[]>([])
const uploadFilesProgress = ref<number | null>(null)
const isFilesUploading = ref<boolean>(false)

const confirmPopup = ref<InstanceType<typeof PopupConfirm> | null>(null)
const unsavedPopup = ref<InstanceType<typeof PopupConfirm> | null>(null)

/**
 * Columns of the file list. A click on a name opens the file or the folder.
 *
 * @returns Columns with translated titles.
 */
const columns = computed((): TableColumn<FileTableRow>[] => [
  {
    field: "name",
    type: "icon-text",
    params: {
      label: {
        value: t("servers.server.files.columns.name"),
        highlighted: true
      },
      iconField: "icon",
      iconSize: "small",
      action: (row) => handleOpen(row)
    }
  },
  {
    field: "type_label",
    type: "text",
    params: {
      label: {
        value: t("servers.server.files.columns.type"),
        highlighted: false
      }
    }
  },
  {
    field: "size_label",
    type: "text",
    params: {
      label: {
        value: t("servers.server.files.columns.size"),
        highlighted: false
      }
    }
  },
  {
    field: "modified_at",
    type: "text",
    params: {
      label: {
        value: t("servers.server.files.columns.modifiedAt"),
        highlighted: false
      }
    }
  }
])

/**
 * Lists what can be created.
 *
 * @returns Options for the select field.
 */
const createTypeOptions = computed((): SelectOption[] => [
  {
    value: "file",
    label: t("servers.server.files.types.file")
  },
  {
    value: "directory",
    label: t("servers.server.files.types.directory")
  }
])

const FILE_TYPE_MAP: Record<string, FileTypeEntry> = {
  "__directory__": { icon: iconFolder },
  "__default__": { icon: iconDefault, language: "plaintext" },
  "json": { icon: iconJson, language: "json" },
  "xml": { icon: iconXml, language: "xml" },
  "yml": { icon: iconYaml, language: "yaml" },
  "yaml": { icon: iconYaml, language: "yaml" },
  "sh": { icon: iconBash, language: "shell" },
  "bat": { icon: iconBash, language: "shell" },
  "log": { icon: iconLog, language: "plaintext" },
  "cfg": { icon: iconSettings, language: "properties" },
  "ini": { icon: iconSettings, language: "properties" },
  "properties": { icon: iconSettings, language: "properties" },
  "zip": { icon: iconZip, language: "plaintext" },
  "dll": { icon: iconDll, language: "plaintext" },
  "exe": { icon: iconExe, language: "plaintext" },
  "png": { icon: iconImage, language: "plaintext" },
  "jpg": { icon: iconImage, language: "plaintext" },
  "jpeg": { icon: iconImage, language: "plaintext" },
  "ico": { icon: iconImage, language: "plaintext" },
  "lua": { icon: iconLua, language: "lua" },
  "jar": { icon: iconJar, language: "plaintext" }
}

/**
 * Builds the menu of a row. Actions the user has no permission for are left out,
 * extraction is only there for ZIP archives.
 *
 * @param row - File or folder.
 * @returns Entries for {@link ButtonActions}.
 */
function actionsMenuItems(row: FileTableRow): Array<ActionsMenuButton> {
  return [
    {
      label: t("servers.server.files.actions.open"),
      name: "file-open",
      icon: openIcon,
      show: hasServerFilesViewAccess.value,
      action: () => handleOpen(row),
    },
    {
      label: t("servers.server.files.actions.rename"),
      name: "file-rename-popup",
      icon: editIcon,
      show: hasServerFilesUpdateAccess.value,
      action: () => openRenamePopup(row),
    },
    {
      label: t("servers.server.files.actions.download"),
      name: "file-download",
      icon: downloadIcon,
      show: hasServerFilesDownloadAccess.value,
      action: () => handleDownloadOne(row),
    },
    {
      label: t("servers.server.files.actions.duplicate"),
      name: "file-duplicate",
      icon: duplicateIcon,
      show: hasServerFilesCreateAccess.value,
      action: () => handleDuplicateOne(row),
    },
    {
      label: t("servers.server.files.actions.move"),
      name: "file-move-popup",
      icon: moveIcon,
      show: hasServerFilesUpdateAccess.value,
      action: () => openMovePopup([row.path]),
    },
    {
      label: t("servers.server.files.actions.extract"),
      name: "file-extract",
      icon: filesIcon,
      show: hasServerFilesExtractAccess.value && row.format === "zip",
      action: () => handleExtract(row.path),
    },
    {
      label: t("servers.server.files.actions.delete"),
      name: "file-delete-popup",
      icon: trashIcon,
      danger: true,
      show: hasServerFilesDeleteAccess.value,
      action: () => handleDeleteOne(row.path),
    },
  ].filter(item => item.show)
}

/**
 * Finds how to show an entry by its name.
 *
 * @param name - Name with the extension.
 * @param type - File or folder.
 * @returns Icon and, for known text files, the highlighting.
 */
function resolveFileType(name: string, type: FileType): FileTypeEntry {
  if (type === "directory") return FILE_TYPE_MAP["__directory__"] as FileTypeEntry
  const lower = name.toLowerCase()
  if (FILE_TYPE_MAP[lower]) return FILE_TYPE_MAP[lower]
  const ext = lower.includes(".") ? lower.split(".").pop()! : ""
  if (ext && FILE_TYPE_MAP[ext]) return FILE_TYPE_MAP[ext]
  return FILE_TYPE_MAP["__default__"] as FileTypeEntry
}

/**
 * Gets the icon of an entry, see {@link resolveFileType}.
 *
 * @param name - Name with the extension.
 * @param type - File or folder.
 * @returns SVG markup.
 */
function getFileIcon(name: string, type: FileType): string {
  return resolveFileType(name, type).icon
}

/**
 * Gets the highlighting for a file, see {@link resolveFileType}.
 *
 * @param name - Name with the extension.
 * @returns Language name for {@link Editor}.
 */
function getEditorLanguage(name: string): string {
  return resolveFileType(name, "file").language ?? "plaintext"
}

/**
 * Loads the opened folder. The search of {@link useTableStore} is applied here, the backend always sends the whole
 * folder; the counters then count only the files that were found.
 */
async function fetchFiles(): Promise<void> {
  if (isFilesLoading.value) return

  isFilesLoading.value = true
  const search = tableStore.getSearch(tableStoreId)

  try {
    listData.value = await httpFilesApiService.getList(props.serverId!, {
      path: currentPath.value,
    })

    if (search) {
      const searchLower = search.toLowerCase()
      const filtered = listData.value.files.filter(
        file => file.name.toLowerCase().includes(searchLower)
      )

      listData.value = {
        ...listData.value,
        files: filtered,
        total_files: filtered.filter(file => file.type !== "directory").length,
        total_directories: filtered.filter(file => file.type === "directory").length,
      }
    }
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.files.fetch.error")),
    })
    listData.value = null
  } finally {
    listedDepth.value = pathHistory.value.length
    isFilesLoading.value = false
  }
}

/**
 * Opens a folder and remembers the current one for {@link navigateBack}. A click while a list is loading is ignored,
 * otherwise a double click would go two folders deep.
 *
 * @param path - Path of the folder.
 */
function navigateInto(path: string): void {
  if (isFilesLoading.value) return

  pathHistory.value.push(currentPath.value)
  currentPath.value = path
  tableStore.clearSelected(tableStoreId)
  fetchFiles()
}

/**
 * Returns to the folder opened before. A click while a list is loading is ignored.
 */
function navigateBack(): void {
  if (isFilesLoading.value) return

  const prev = pathHistory.value.pop()
  if (prev !== undefined) {
    currentPath.value = prev
    tableStore.clearSelected(tableStoreId)
    fetchFiles()
  }
}

/**
 * Opens a row: the `..` row goes back, a folder is entered, a file opens in the editor.
 *
 * @param row - Clicked row.
 */
function handleOpen(row: FileTableRow): void {
  if (row.id === "__back__") {
    navigateBack()
  } else if (row.type === "directory") {
    navigateInto(row.path)
  } else {
    openFile(row)
  }
}

/**
 * Loads a file and opens it in the editor.
 *
 * @param row - File.
 */
async function openFile(row: FileTableRow): Promise<void> {
  if (isFileLoading.value) return

  isFileLoading.value = true

  try {
    openedFile.value = await httpFilesApiService.getContent(props.serverId!, {
      path: row.path
    })
    isFileEditing.value = true
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.files.open.error")),
    })
  } finally {
    isFileLoading.value = false
  }
}

/**
 * Saves the text of the editor. The editor stays open.
 */
async function handleSaveContent(): Promise<void> {
  const file = openedFile.value

  if (!file || isFileSaving.value) return

  const content = fileEditorRef.value?.getValue() ?? ""
  isFileSaving.value = true

  try {
    await httpFilesApiService.saveContent(props.serverId!, {
      path: file.path,
      content,
    })
    file.content = content
    notify({
      type: "success",
      text: t("servers.server.files.save.success")
    })
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.files.save.error")),
    })
  } finally {
    isFileSaving.value = false
  }
}

/**
 * Closes the editor. With unsaved changes it asks first.
 */
function handleCloseEditor(): void {
  if (hasUnsavedChanges.value) {
    unsavedPopup.value?.open(closeEditor)
  } else {
    closeEditor()
  }
}

/**
 * Stops leaving the page with unsaved changes and repeats it after the confirmation. The login page is always
 * opened: the session has already ended, so nothing could be saved.
 *
 * @param to - Page to open.
 * @param from - Current page.
 * @returns `true` to let the navigation go on.
 */
function guardNavigation(to: RouteLocationNormalized, from: RouteLocationNormalized): boolean {
  if (!hasUnsavedChanges.value || to.path === from.path || to.name === RouteEnum.LOGIN) return true

  unsavedPopup.value?.open(async () => {
    closeEditor()
    await router.push(to.fullPath)
  })

  return false
}

/**
 * Makes the browser ask before the tab with unsaved changes is closed or reloaded.
 * The router does not see it, see {@link guardNavigation}.
 *
 * @param event - Event of the browser.
 */
function handleBeforeUnload(event: BeforeUnloadEvent): void {
  if (hasUnsavedChanges.value) event.preventDefault()
}

/**
 * Closes the editor and drops its text.
 */
function closeEditor(): void {
  isFileEditing.value = false
  openedFile.value = null
  editedContent.value = null
}

/**
 * Downloads one row.
 *
 * @param row - File or folder.
 */
async function handleDownloadOne(row: FileTableRow): Promise<void> {
  await downloadPaths([row.path])
}

/**
 * Downloads the selected rows as one archive.
 */
async function handleDownloadSelected(): Promise<void> {
  await downloadPaths(selectedPaths.value)
}

/**
 * Asks for a ZIP archive and hands it to the browser as a download.
 *
 * @param paths - Paths to pack.
 */
async function downloadPaths(paths: string[]): Promise<void> {
  if (isFilesDownloading.value) return

  isFilesDownloading.value = true

  try {
    const blob = await httpFilesApiService.download(props.serverId!, { paths })
    const url = URL.createObjectURL(blob)
    const element = document.createElement("a")
    element.href = url
    element.download = `cobalt_server_${props.serverId}_files.zip`
    document.body.appendChild(element)
    element.click()
    element.remove()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.files.download.error")),
    })
  } finally {
    isFilesDownloading.value = false
  }
}

/**
 * Copies one row.
 *
 * @param row - File or folder.
 */
async function handleDuplicateOne(row: FileTableRow): Promise<void> {
  await duplicatePaths([row.path])
}

/**
 * Copies the selected rows.
 */
async function handleDuplicateSelected(): Promise<void> {
  await duplicatePaths(selectedPaths.value)
}

/**
 * Sends a duplicate request for the given paths and refreshes the file list.
 *
 * @param paths - Array of absolute paths to duplicate.
 */
async function duplicatePaths(paths: string[]): Promise<void> {
  if (isFilesDuplicating.value) return

  isFilesDuplicating.value = true

  try {
    await httpFilesApiService.duplicate(props.serverId!, { paths })
    notify({
      type: "success",
      text: t("servers.server.files.duplicate.success")
    })
    await fetchFiles()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.files.duplicate.error")),
    })
  } finally {
    isFilesDuplicating.value = false
  }
}

/**
 * Opens the confirm popup before deleting a single file or directory.
 *
 * @param path - Absolute path of the entry to delete.
 */
function handleDeleteOne(path: string): void {
  confirmPopup.value?.open(async () => await deletePaths([path]))
}

/**
 * Opens the confirm popup before deleting all currently selected rows.
 */
function handleDeleteSelected(): void {
  confirmPopup.value?.open(async () => await deletePaths(selectedPaths.value))
}

/**
 * Sends a delete request for the given paths, removes them from the
 * selection and refreshes the file list.
 *
 * @param paths - Array of absolute paths to delete.
 */
async function deletePaths(paths: string[]): Promise<void> {
  if (isFilesDeleting.value) return

  isFilesDeleting.value = true

  try {
    await httpFilesApiService.delete(props.serverId!, { paths })
    notify({
      type: "success",
      text: t("servers.server.files.delete.success")
    })
    tableStore.removeSelected(tableStoreId, paths)
    fetchFiles()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.files.delete.error")),
    })
  } finally {
    isFilesDeleting.value = false
  }
}

/**
 * Opens the form for a new file or folder. Values typed before the popup was closed are still there.
 */
function openCreatePopup(): void {
  createFilePopup.value?.open()
}

/**
 * Creates a file or a folder in the opened folder and loads the list again.
 *
 * @param close - Closes the popup, called only on success.
 */
async function handleCreate(close: () => void): Promise<void> {
  if (isFileCreating.value) return

  isFileCreating.value = true

  const path = currentPath.value.replace(/\/$/, "") + "/" + createFileName.value

  try {
    await httpFilesApiService.create(props.serverId!, { path, type: createFileType.value })
    notify({
      type: "success",
      text: t("servers.server.files.create.success")
    })
    close()
    createFileName.value = ""
    createFileType.value = "file"
    fetchFiles()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.files.create.error")),
    })
  } finally {
    isFileCreating.value = false
  }
}

/**
 * Loads the list again and confirms it with a notification.
 */
async function handleReload(): Promise<void> {
  if (isFilesReloading.value) return

  isFilesReloading.value = true

  try {
    await fetchFiles()

    if (listData.value) {
      notify({
        type: "success",
        text: t("servers.server.files.reload.success")
      })
    }
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.files.reload.error")),
    })
  } finally {
    isFilesReloading.value = false
  }
}

/**
 * Opens the form for a new name, the current one is filled in.
 *
 * @param row - File or folder.
 */
function openRenamePopup(row: FileTableRow): void {
  renameFileTargetPath.value = row.path
  renameFileName.value = row.name
  renameFilePopup.value?.open()
}

/**
 * Renames the entry of {@link openRenamePopup}.
 *
 * @param close - Closes the popup, called only on success.
 */
async function handleRename(close: () => void): Promise<void> {
  if (isFileRenaming.value) return

  isFileRenaming.value = true

  try {
    await httpFilesApiService.rename(props.serverId!, {
      path: renameFileTargetPath.value,
      name: renameFileName.value,
    })
    notify({
      type: "success",
      text: t("servers.server.files.rename.success")
    })
    close()
    fetchFiles()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.files.rename.error")),
    })
  } finally {
    isFileRenaming.value = false
  }
}

/**
 * Opens the form for the target folder. A folder typed before the popup was closed is still there.
 *
 * @param paths - Paths to move.
 */
function openMovePopup(paths: string[]): void {
  moveFilesPaths.value = paths
  moveFilesPopup.value?.open()
}

/**
 * Moves the entries of {@link openMovePopup} and removes them from the selection.
 *
 * @param close - Closes the popup, called only on success.
 */
async function handleMove(close: () => void): Promise<void> {
  if (isFilesMoving.value) return

  isFilesMoving.value = true

  try {
    await httpFilesApiService.move(props.serverId!, {
      paths: moveFilesPaths.value,
      destination_path: moveFilesDestination.value,
    })
    notify({
      type: "success",
      text: t("servers.server.files.move.success")
    })
    tableStore.clearSelected(tableStoreId)
    close()
    moveFilesDestination.value = ""
    fetchFiles()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.files.move.error")),
    })
  } finally {
    isFilesMoving.value = false
  }
}

/**
 * Extracts an archive next to it. Only one archive at a time.
 *
 * @param path - Path of the archive.
 */
async function handleExtract(path: string): Promise<void> {
  if (isFileExtracting.value) return

  isFileExtracting.value = true

  try {
    await httpFilesApiService.extract(props.serverId!, { path })
    notify({
      type: "success",
      text: t("servers.server.files.extract.success")
    })
    fetchFiles()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.files.extract.error")),
    })
  } finally {
    isFileExtracting.value = false
  }
}

/**
 * Opens the upload form. A running upload keeps its files and its progress.
 */
function openUploadPopup(): void {
  if (!isFilesUploading.value) {
    uploadFilesFiles.value = []
  }
  uploadFilesPopup.value?.open()
}

/**
 * Tells the user that a running upload goes on after the popup is closed.
 */
function handleUploadPopupBeforeClose(): void {
  if (isFilesUploading.value) {
    notify({
      type: "warn",
      text: t("servers.server.files.upload.background")
    })
  }
}

/**
 * Uploads the chosen files to the opened folder and loads the list again.
 *
 * @param close - Closes the popup, called only on success.
 */
async function handleUpload(close: () => void): Promise<void> {
  if (isFilesUploading.value || !uploadFilesFiles.value.length) return

  isFilesUploading.value = true
  uploadFilesProgress.value = 0

  try {
    await httpFilesApiService.upload(props.serverId!, {
      path: currentPath.value,
      files: uploadFilesFiles.value,
    }, (percent) => {
      uploadFilesProgress.value = percent
    })
    notify({
      type: "success",
      text: t("servers.server.files.upload.success")
    })
    isFilesUploading.value = false
    uploadFilesProgress.value = null
    close()
    fetchFiles()
  } catch (error: unknown) {
    notify({
      type: "error",
      text: getErrorMessage(error, t("servers.server.files.upload.error")),
    })
  } finally {
    uploadFilesProgress.value = null
    isFilesUploading.value = false
  }
}

/**
 * Loads the list again after a change of the search.
 */
function handleSearchChange(): void {
  fetchFiles()
}

/**
 * Loads the list again after a change of the sorting.
 */
function handleSortChange(): void {
  fetchFiles()
}

/**
 * Formats a size for the table.
 *
 * @param bytes - Size in bytes, `null` for a folder.
 * @returns Text with a unit, for example `1.23 MB`.
 */
function formatSize(bytes: number | null): string {
  if (bytes === null) return "-"
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(2)} KB`
  if (bytes < 1024 * 1024 * 1024) return `${(bytes / 1024 / 1024).toFixed(2)} MB`
  return `${(bytes / 1024 / 1024 / 1024).toFixed(2)} GB`
}

/**
 * Turns the files into rows. In a subfolder the first row is `..`, which goes back.
 *
 * @returns Rows for {@link Table}.
 */
const rows = computed((): Array<FileTableRow> => {
  const fileRows = listData.value?.files.map(file => ({
    id: file.path,
    name: file.name,
    path: file.path,
    type: file.type,
    type_label: file.type === "directory"
      ? t("servers.server.files.types.directory")
      : file.format
        ? file.format.toUpperCase()
        : t("servers.server.files.types.file"),
    format: file.format,
    icon: getFileIcon(file.name, file.type),
    size_label: formatSize(file.size),
    modified_at: localeHelper.formatDateTime(file.modified_at),
  })) ?? []

  if (listedDepth.value === 0) return fileRows

  return [
    {
      id: "__back__",
      name: "..",
      path: "",
      type: "directory",
      type_label: "",
      format: "",
      icon: getFileIcon("", "directory"),
      size_label: "",
      modified_at: "",
    },
    ...fileRows,
  ]
})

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
 * Gets the selected rows. Their IDs are the paths.
 *
 * @returns Paths.
 */
const selectedPaths = computed((): string[] =>
  [...tableStore.getSelected(tableStoreId)] as string[]
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_FILES_VIEW}.
 */
const hasServerFilesViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_FILES_VIEW)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_FILES_CREATE}.
 */
const hasServerFilesCreateAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_FILES_CREATE)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_FILES_UPDATE}.
 */
const hasServerFilesUpdateAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_FILES_UPDATE)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_FILES_DELETE}.
 */
const hasServerFilesDeleteAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_FILES_DELETE)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_FILES_UPLOAD}.
 */
const hasServerFilesUploadAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_FILES_UPLOAD)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_FILES_DOWNLOAD}.
 */
const hasServerFilesDownloadAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_FILES_DOWNLOAD)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVER_FILES_EXTRACT}.
 */
const hasServerFilesExtractAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVER_FILES_EXTRACT)
)

/**
 * Checks whether the editor has changes. A user who may not save has none.
 *
 * @returns `true` if they would be lost.
 */
const hasUnsavedChanges = computed((): boolean =>
  hasServerFilesUpdateAccess.value
  && editedContent.value !== null
  && editedContent.value !== openedFile.value?.content
)

onBeforeRouteLeave(guardNavigation)
onBeforeRouteUpdate(guardNavigation)

onMounted(() => {
  window.addEventListener("beforeunload", handleBeforeUnload)

  if (props.mode !== "empty" && hasServerFilesViewAccess.value) {
    fetchFiles()
  }
})

onUnmounted(() => {
  window.removeEventListener("beforeunload", handleBeforeUnload)
  tableStore.clear(tableStoreId)
})
</script>

<style scoped lang="scss">
.files {
  min-height: 500px;
  display: flex;
  flex-direction: column;

  .heading {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: $space-xl;
    padding: $space-xl;
  }

  :deep(.table) {
    .footer {
      .counter {
        width: unset;
        flex: 1;
      }
    }
  }

  .editor {
    display: flex;
    flex-direction: column;
    flex: 1;
    min-height: 0;

    .header {
      display: flex;
      align-items: center;
      padding: $space-md $space-xl;
      background-color: var(--color-block-alt);

      .filename {
        font-size: $font-sm;
        font-weight: 600;
        color: var(--color-description);
      }
    }

    :deep(.codemirror-editor) {
      flex: 1;
      min-height: 0;
    }

    .footer {
      display: flex;
      gap: $space-md;
      padding: $space-xl;
      border-top: 1px solid var(--color-border);
    }
  }

  .message {
    height: 100%;
    justify-content: center;
  }
}

@media (max-width: 768px) {
  .files {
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

    :deep(.table) {
      .footer {
        .actions {
          width: 100%;
        }

        .counter {
          width: 100%;
          flex: unset;
          text-align: center;
        }
      }
    }

    .editor {
      .header {
        padding: $space-md $space-lg;
      }

      .footer {
        gap: $space-lg;
        padding: $space-lg;
      }
    }
  }
}
</style>

<style lang="scss">
.create-file-popup,
.rename-file-popup,
.move-file-popup,
.upload-file-popup {
  .actions {
    width: 100%;
    display: flex;
    justify-content: space-between;
    gap: $space-xl;
  }
}

@media (max-width: 768px) {
  .create-file-popup,
  .rename-file-popup,
  .move-file-popup,
  .upload-file-popup {
    .actions {
      gap: $space-md;
    }
  }
}
</style>