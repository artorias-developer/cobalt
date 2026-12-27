/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Request body of {@link IHttpAuthApiService.login}.
 */
export interface AuthLoginRequest {
  login: string
  password: string
}

/**
 * Request body of {@link IHttpAuthApiService.updateCredentials}. A new password needs the old one.
 */
export interface AuthChangeCredentialsRequest {
  login?: string
  old_password?: string
  new_password?: string
}