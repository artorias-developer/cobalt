/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { IHttpClient, IHttpUsersApiService } from "@/contracts"
import type {
  UserEntity,
  UserMeEntity,
  UsersPageEntity,
  UsersPageRequest,
  UserCreateRequest,
  UserUpdateRequest
} from "@/types"

/**
 * Requests of `/api/v1/users`, see {@link IHttpUsersApiService}.
 */
export class HttpUsersApiService implements IHttpUsersApiService {
  private readonly prefix = "/api/v1/users"
  private readonly client: IHttpClient

  constructor(client: IHttpClient) {
    this.client = client
  }

  /** {@inheritDoc IHttpUsersApiService.getMe} */
  async getMe(): Promise<UserMeEntity> {
    return this.client.get<UserMeEntity>(`${this.prefix}/me`)
  }

  /** {@inheritDoc IHttpUsersApiService.getPage} */
  async getPage(params: UsersPageRequest): Promise<UsersPageEntity> {
    return this.client.get<UsersPageEntity>(`${this.prefix}/`, { params })
  }

  /** {@inheritDoc IHttpUsersApiService.getOne} */
  async getOne(userId: number): Promise<UserEntity> {
    return this.client.get<UserEntity>(`${this.prefix}/${userId}`)
  }

  /** {@inheritDoc IHttpUsersApiService.createOne} */
  async createOne(data: UserCreateRequest): Promise<UserEntity> {
    return this.client.post<UserEntity>(`${this.prefix}/`, data)
  }

  /** {@inheritDoc IHttpUsersApiService.updateOne} */
  async updateOne(userId: number, data: UserUpdateRequest): Promise<UserEntity> {
    return this.client.patch<UserEntity>(`${this.prefix}/${userId}`, data)
  }

  /** {@inheritDoc IHttpUsersApiService.deleteOne} */
  async deleteOne(userId: number): Promise<void> {
    return this.client.delete<void>(`${this.prefix}/${userId}`)
  }

  /** {@inheritDoc IHttpUsersApiService.deleteMany} */
  async deleteMany(ids: number[]): Promise<void> {
    return this.client.delete<void>(`${this.prefix}/batch`, { data: ids })
  }
}