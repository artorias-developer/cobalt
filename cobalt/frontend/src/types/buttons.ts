/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import type { Color } from "@/types"

/**
 * Where the browser opens a link.
 */
export type ButtonTarget = "_blank" | "_self" | "_parent" | "_top"
/**
 * Position of the content inside a wide button.
 */
export type ButtonAlign = "start" | "center"

/**
 * Network of a cryptocurrency with the address for it.
 */
export type WalletNetwork = {
  name: string
  address: string
  icon?: string
}

/**
 * Button that opens the addresses of one cryptocurrency, see {@link WalletNetwork}.
 */
export type WalletButton = {
  name: string
  icon: string
  networks: Array<WalletNetwork>
  baseColor: Color
  hoverColor: Color
}

/**
 * Fields all kinds of {@link MenuButton} share. A button with `isVisible: false` is not shown,
 * usually because the user lacks a permission.
 */
type MenuButtonBase = {
  text?: string
  icon: string
  baseColor: Color
  hoverColor: Color
  name?: string
  isVisible?: boolean
}

/**
 * Menu button that opens a page of the dashboard.
 */
export type RouteMenuButton = MenuButtonBase & {
  type: "router-link"
  url: string
}

/**
 * Menu button that opens another site.
 */
export type LinkMenuButton = MenuButtonBase & {
  type: "a"
  url: string
  external?: boolean
}

/**
 * Menu button that runs a function.
 */
export type ActionMenuButton = MenuButtonBase & {
  type: "button"
  action: () => void
}

/**
 * Any menu button. `type` says which one it is and which fields it has.
 */
export type MenuButton = RouteMenuButton | LinkMenuButton | ActionMenuButton

/**
 * Entry of the menu behind {@link ButtonActions}. A `danger` one is red.
 */
export type ActionsMenuButton = {
  label: string
  icon: string
  name?: string
  danger?: boolean
  action: () => void
}