/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IHttpClient, IHttpRolesApiService } from "@/contracts"
import type {
  RoleEntity,
  RolesPageEntity,
  RolesPageRequest,
  RoleCreateRequest,
  RoleUpdateRequest
} from "@/types"

/**
 * Requests of `/api/v1/roles`, see {@link IHttpRolesApiService}.
 */
export class HttpRolesApiService implements IHttpRolesApiService {
  private readonly prefix = "/api/v1/roles"
  private readonly client: IHttpClient

  constructor(client: IHttpClient) {
    this.client = client
  }

  /** {@inheritDoc IHttpRolesApiService.getPage} */
  async getPage(params: RolesPageRequest): Promise<RolesPageEntity> {
    return this.client.get<RolesPageEntity>(`${this.prefix}/`, { params })
  }

  /** {@inheritDoc IHttpRolesApiService.getOne} */
  async getOne(roleId: number): Promise<RoleEntity> {
    return this.client.get<RoleEntity>(`${this.prefix}/${roleId}`)
  }

  /** {@inheritDoc IHttpRolesApiService.createOne} */
  async createOne(data: RoleCreateRequest): Promise<RoleEntity> {
    return this.client.post<RoleEntity>(`${this.prefix}/`, data)
  }

  /** {@inheritDoc IHttpRolesApiService.updateOne} */
  async updateOne(roleId: number, data: RoleUpdateRequest): Promise<RoleEntity> {
    return this.client.patch<RoleEntity>(`${this.prefix}/${roleId}`, data)
  }

  /** {@inheritDoc IHttpRolesApiService.deleteOne} */
  async deleteOne(roleId: number): Promise<void> {
    return this.client.delete<void>(`${this.prefix}/${roleId}`)
  }

  /** {@inheritDoc IHttpRolesApiService.deleteMany} */
  async deleteMany(ids: number[]): Promise<void> {
    return this.client.delete<void>(`${this.prefix}/batch`, { data: ids })
  }
}