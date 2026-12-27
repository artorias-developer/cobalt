/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Size of the header of a block.
 */
export type BlockHeaderSize = "small" | "large"
/**
 * Whether a block has data to show or is an empty placeholder.
 */
export type BlockMode = "filled" | "empty"
/**
 * What a block that is used in several places shows: the host, one game server or nothing yet.
 */
export type UniversalBlockMode = "host" | "server" | "empty"

/**
 * One line of a block with details. `value` is `null` until it is loaded; a `copyable` one gets a copy button.
 */
export type InfoField = {
  label: string
  value: string | null
  copyable?: boolean
}
