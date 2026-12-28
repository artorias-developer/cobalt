/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type {
  FileContentEntity,
  FilesListEntity,
  FilesListRequest,
  FileGetContentRequest,
  FileSaveContentRequest,
  FilesMoveRequest,
  FileRenameRequest,
  FilesDuplicateRequest,
  FilesDeleteRequest,
  FilesDownloadRequest,
  FileCreateRequest,
  FilesUploadRequest,
  FilesExtractRequest
} from "@/types"

/**
 * Files of one game server. All paths start at the server folder and cannot leave it.
 * Implemented by {@link HttpFilesApiService}.
 */
export interface IHttpFilesApiService {
  /**
   * Gets the content of a folder, folders first.
   *
   * @param serverId - Server ID.
   * @param params - Folder path.
   * @returns Files and folders with their totals.
   */
  getList(serverId: number, params: FilesListRequest): Promise<FilesListEntity>

  /**
   * Reads a text file for the editor. The backend refuses files that are too large or are not text.
   *
   * @param serverId - Server ID.
   * @param params - File path.
   * @returns Text of the file and its format, used to choose the highlighting.
   */
  getContent(serverId: number, params: FileGetContentRequest): Promise<FileContentEntity>

  /**
   * Replaces the text of an existing file.
   *
   * @param serverId - Server ID.
   * @param data - File path and the new text.
   */
  saveContent(serverId: number, data: FileSaveContentRequest): Promise<void>

  /**
   * Creates a file or a folder.
   *
   * @param serverId - Server ID.
   * @param data - Path, type and, for a file, optional text of the new entry.
   */
  create(serverId: number, data: FileCreateRequest): Promise<void>

  /**
   * Uploads files to a folder.
   *
   * @param serverId - Server ID.
   * @param data - Target folder and the files.
   * @param onProgress - Called with the uploaded part in percent (0–100) while the files are being sent.
   */
  upload(serverId: number, data: FilesUploadRequest, onProgress?: (percent: number) => void): Promise<void>

  /**
   * Downloads files and folders packed into one ZIP archive, see {@link IHttpClient.download}.
   *
   * @param serverId - Server ID.
   * @param data - Paths to pack.
   * @param onError - Called with the message of the backend if there is no archive, `null` if it cannot be read.
   */
  download(serverId: number, data: FilesDownloadRequest, onError: (message: string | null) => void): void

  /**
   * Moves files and folders to another folder.
   *
   * @param serverId - Server ID.
   * @param data - Paths to move and the target folder.
   */
  move(serverId: number, data: FilesMoveRequest): Promise<void>

  /**
   * Renames a file or a folder, it stays in the same place.
   *
   * @param serverId - Server ID.
   * @param data - Path and the new name.
   */
  rename(serverId: number, data: FileRenameRequest): Promise<void>

  /**
   * Creates a copy of files and folders next to the originals.
   *
   * @param serverId - Server ID.
   * @param data - Paths to copy.
   */
  duplicate(serverId: number, data: FilesDuplicateRequest): Promise<void>

  /**
   * Extracts a ZIP archive that is already on the server.
   *
   * @param serverId - Server ID.
   * @param data - Archive path and the target folder.
   */
  extract(serverId: number, data: FilesExtractRequest): Promise<void>

  /**
   * Deletes files and folders with everything inside.
   *
   * @param serverId - Server ID.
   * @param data - Paths to delete.
   */
  delete(serverId: number, data: FilesDeleteRequest): Promise<void>
}