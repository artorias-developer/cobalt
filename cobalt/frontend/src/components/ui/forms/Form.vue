<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <form
    :id="id"
    @submit.prevent="handleSubmit"
    @keydown.enter="handleEnter"
    tabindex="-1"
  >
    <slot/>
  </form>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { provide, ref } from "vue"
import { useNotification } from "@kyvg/vue3-notification"

import { FORM_KEY } from "@/constants"
import type { FormField } from "@/types"

const props = defineProps<{
  id?: string
  onSubmit?: () => void
}>()

defineExpose({
  validate
})

const { notify } = useNotification()
const { t } = useI18n()

const fields = ref<Map<symbol, FormField>>(new Map())

/**
 * Runs `onSubmit` after a click on the submit button.
 */
function handleSubmit(): void {
  props.onSubmit?.()
}

/**
 * Runs `onSubmit` on Enter. Shift+Enter is left for a new line, and on buttons and links the key is already
 * a click. The default action is prevented, otherwise the browser would submit the form a second time.
 *
 * @param event - Key press inside the form.
 */
function handleEnter(event: KeyboardEvent): void {
  if (event.shiftKey) {
    return
  }

  if ((event.target as HTMLElement).closest("button, a")) {
    return
  }

  event.preventDefault()
  props.onSubmit?.()
}

/**
 * Adds a required field to the check. The fields call it themselves through {@link FORM_KEY}.
 *
 * @param id - Unique key of the field.
 * @param field - Name for the message and a way to read the value.
 */
function register(id: symbol, field: FormField): void {
  fields.value.set(id, field)
}

/**
 * Removes a field from the check when it leaves the page.
 *
 * @param id - Key used in {@link register}.
 */
function unregister(id: symbol): void {
  fields.value.delete(id)
}

/**
 * Checks that all required fields are filled. It stops at the first empty one and shows a notification with its name.
 *
 * @returns `true` if the form can be sent.
 */
function validate(): boolean {
  for (const field of fields.value.values()) {
    const value = field.getValue()
    const empty = value === undefined || value === null || value === "" || (Array.isArray(value) && value.length === 0)

    if (empty) {
      notify({
        type: "warn",
        text: t("common.form.required", { field: field.name })
      })

      return false
    }
  }

  return true
}

provide(FORM_KEY, {
  register,
  unregister
})
</script>

<style scoped lang="scss">
form {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  gap: $space-xl;
  outline: none;
  overflow-y: auto;
  @include scrollbar();
  box-sizing: border-box;
}

@media (max-width: 768px) {
  form {
    gap: $space-lg;
  }
}
</style>