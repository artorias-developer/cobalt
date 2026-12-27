/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Cookies set by the backend. The session is `HttpOnly`, so scripts cannot read it.
 */
export enum CookieEnum {
  SESSION_KEY = "session_id",
  LANGUAGE_KEY = "language"
}