/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { FileType } from "@/types"

/**
 * Query of {@link IHttpFilesApiService.getList}.
 */
export interface FilesListRequest {
  path: string
}

/**
 * Query of {@link IHttpFilesApiService.getContent}.
 */
export interface FileGetContentRequest {
  path: string
}

/**
 * Request body of {@link IHttpFilesApiService.saveContent}. `content` replaces the whole file.
 */
export interface FileSaveContentRequest {
  path: string
  content: string
}

/**
 * Request body of {@link IHttpFilesApiService.move}.
 */
export interface FilesMoveRequest {
  paths: string[]
  destination_path: string
}

/**
 * Request body of {@link IHttpFilesApiService.rename}. `name` is a name and not a path.
 */
export interface FileRenameRequest {
  path: string
  name: string
}

/**
 * Request body of {@link IHttpFilesApiService.duplicate}.
 */
export interface FilesDuplicateRequest {
  paths: string[]
}

/**
 * Request body of {@link IHttpFilesApiService.delete}.
 */
export interface FilesDeleteRequest {
  paths: string[]
}

/**
 * Request body of {@link IHttpFilesApiService.download}.
 */
export interface FilesDownloadRequest {
  paths: string[]
}

/**
 * Request body of {@link IHttpFilesApiService.create}. `content` is only for files.
 */
export interface FileCreateRequest {
  path: string
  content?: string
  type: FileType
}

/**
 * Data of {@link IHttpFilesApiService.upload}, sent as a form and not as JSON.
 */
export interface FilesUploadRequest {
  path: string
  files: File[]
}

/**
 * Request body of {@link IHttpFilesApiService.extract}. Without `destination_path` the backend chooses the folder.
 */
export interface FilesExtractRequest {
  path: string
  destination_path?: string
}