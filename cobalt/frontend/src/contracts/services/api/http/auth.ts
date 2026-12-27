/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { AuthLoginRequest, AuthChangeCredentialsRequest } from "@/types"

/**
 * Sign-in, sign-out and own credentials. Implemented by {@link HttpAuthApiService}.
 */
export interface IHttpAuthApiService {
  /**
   * Signs a user in. The session comes back as an `HttpOnly` cookie, so there is no token to store.
   *
   * @param data - Login and password.
   */
  login(data: AuthLoginRequest): Promise<void>

  /**
   * Ends the current session on the server. The other sessions of the user stay valid.
   */
  logout(): Promise<void>

  /**
   * Changes the login or the password of the current user. A new password ends all other sessions of the user,
   * the current one stays valid.
   *
   * @param data - Current password and the new values; a value that is left out does not change.
   */
  updateCredentials(data: AuthChangeCredentialsRequest): Promise<void>
}