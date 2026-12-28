/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IHttpClient, IHttpFilesApiService } from "@/contracts"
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
 * Requests of `/api/v1/servers/{id}/files`, see {@link IHttpFilesApiService}.
 */
export class HttpFilesApiService implements IHttpFilesApiService {
  private readonly prefix = "/api/v1/servers"
  private readonly client: IHttpClient

  constructor(client: IHttpClient) {
    this.client = client
  }

  /** {@inheritDoc IHttpFilesApiService.getList} */
  async getList(serverId: number, params: FilesListRequest): Promise<FilesListEntity> {
    return this.client.get<FilesListEntity>(`${this.prefix}/${serverId}/files/`, { params })
  }

  /** {@inheritDoc IHttpFilesApiService.getContent} */
  async getContent(serverId: number, params: FileGetContentRequest): Promise<FileContentEntity> {
    return this.client.get<FileContentEntity>(`${this.prefix}/${serverId}/files/content`, { params })
  }

  /** {@inheritDoc IHttpFilesApiService.saveContent} */
  async saveContent(serverId: number, data: FileSaveContentRequest): Promise<void> {
    return this.client.put<void>(`${this.prefix}/${serverId}/files/content`, data)
  }

  /** {@inheritDoc IHttpFilesApiService.create} */
  async create(serverId: number, data: FileCreateRequest): Promise<void> {
    return this.client.post<void>(`${this.prefix}/${serverId}/files/`, data)
  }

  /** {@inheritDoc IHttpFilesApiService.upload} */
  async upload(serverId: number, data: FilesUploadRequest, onProgress?: (percent: number) => void): Promise<void> {
    const formData = new FormData()

    for (const file of data.files) {
      formData.append("files", file)
    }

    return this.client.post<void>(`${this.prefix}/${serverId}/files/upload`, formData, {
      params: {
        path: data.path
      },
      headers: {
        "Content-Type": "multipart/form-data"
      },
      onUploadProgress: (e: ProgressEvent) => {
        if (onProgress && e.total) {
          onProgress(Math.round((e.loaded / e.total) * 100))
        }
      }
    })
  }

  /** {@inheritDoc IHttpFilesApiService.download} */
  download(serverId: number, data: FilesDownloadRequest, onError: (message: string | null) => void): void {
    this.client.download(`${this.prefix}/${serverId}/files/download`, { paths: data.paths }, onError)
  }

  /** {@inheritDoc IHttpFilesApiService.move} */
  async move(serverId: number, data: FilesMoveRequest): Promise<void> {
    return this.client.post<void>(`${this.prefix}/${serverId}/files/move`, data)
  }

  /** {@inheritDoc IHttpFilesApiService.rename} */
  async rename(serverId: number, data: FileRenameRequest): Promise<void> {
    return this.client.post<void>(`${this.prefix}/${serverId}/files/rename`, data)
  }

  /** {@inheritDoc IHttpFilesApiService.duplicate} */
  async duplicate(serverId: number, data: FilesDuplicateRequest): Promise<void> {
    return this.client.post<void>(`${this.prefix}/${serverId}/files/duplicate`, data.paths)
  }

  /** {@inheritDoc IHttpFilesApiService.extract} */
  async extract(serverId: number, data: FilesExtractRequest): Promise<void> {
    return this.client.post<void>(`${this.prefix}/${serverId}/files/extract`, data)
  }

  /** {@inheritDoc IHttpFilesApiService.delete} */
  async delete(serverId: number, data: FilesDeleteRequest): Promise<void> {
    return this.client.delete<void>(`${this.prefix}/${serverId}/files/`, { data: data.paths })
  }
}