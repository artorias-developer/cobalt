/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { PermissionEnum } from "@/types"

/**
 * What {@link Form} gives its fields through {@link FORM_KEY}, so it can check the required ones.
 */
export type FormContext = {
  register: (id: symbol, field: FormField) => void
  unregister: (id: symbol) => void
}

/**
 * Required field of a form: a name for the message and a way to read the current value.
 */
export type FormField = {
  name: string
  getValue: () => unknown
}

/**
 * Option of {@link FormRadioList}.
 */
export type RadioOption = {
  value: string | number
  title: string
  description?: string
  icon?: string
}

/**
 * Option of {@link FormSelect}.
 */
export type SelectOption = {
  value: string | number
  label: string
  icon?: string
}

/**
 * Permission with its translated name.
 */
export type PermissionOption = {
  value: PermissionEnum
  label: string
}

/**
 * Permissions shown together under one title in the role form.
 */
export type PermissionGroup = {
  label: string
  permissions: PermissionOption[]
}