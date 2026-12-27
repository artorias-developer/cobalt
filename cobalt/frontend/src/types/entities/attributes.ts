/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Extra value of a server the game module saved, for example a port or a password. It is always text.
 */
export interface AttributeEntity {
  id: number
  server_id: number
  key: string
  value: string
  created_at: string
  updated_at: string
}