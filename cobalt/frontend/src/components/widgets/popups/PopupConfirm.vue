<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <Popup
    ref="popup"
    class="confirm-popup"
    :adaptive="true"
  >
    <template #content="{ close }">
      <Form
        id="confirm-popup"
        class="form"
        :on-submit="() => handleConfirm(close)"
      >
        <Icon
          :icon="warningIcon"
          base-color="yellow"
          :filled="true"
        />
        <div class="text">
          <span class="title">{{ title ?? $t('common.popups.delete.title') }}</span>
          <span class="message">{{ message ?? $t('common.popups.delete.message') }}</span>
        </div>
      </Form>
      <div class="actions">
        <ButtonSolid
          :text="cancelText ?? $t('common.cancel')"
          color="gray"
          @click="close"
        />
        <ButtonSolid
          submit
          form="confirm-popup"
          :text="$t('common.confirm')"
          color="blue"
          name="confirm"
          :is-loading="isPopupConfirming"
        />
      </div>
    </template>
  </Popup>
</template>

<script setup lang="ts">
import { ref } from "vue"

import Icon from "@/components/ui/Icon.vue"
import Popup from "@/components/ui/Popup.vue"
import Form from "@/components/ui/forms/Form.vue"
import ButtonSolid from "@/components/ui/buttons/ButtonSolid.vue"

import warningIcon from "@/assets/images/svg/warning.svg?raw"

defineProps<{
  title?: string
  message?: string
  cancelText?: string
}>()

const popup = ref<InstanceType<typeof Popup> | null>(null)
const isPopupConfirming = ref<boolean>(false)

let pendingCallback: (() => void | Promise<void>) | null = null

defineExpose({ open, close })

/**
 * Asks for a confirmation.
 *
 * @param onConfirm - Runs after the confirmation. While its promise is running the button shows a spinner.
 */
function open(onConfirm: () => void | Promise<void>): void {
  pendingCallback = onConfirm
  popup.value?.open()
}

/**
 * Closes the popup without running the callback.
 */
function close(): void {
  popup.value?.close()
  pendingCallback = null
}

/**
 * Runs the callback and closes the popup. If the callback throws, the popup stays open for another try.
 *
 * @param closeFn - Closes {@link Popup}.
 */
async function handleConfirm(closeFn: () => void): Promise<void> {
  if (isPopupConfirming.value) return

  isPopupConfirming.value = true

  try {
    await pendingCallback?.()
    pendingCallback = null
    closeFn()
  } finally {
    isPopupConfirming.value = false
  }
}
</script>

<style scoped lang="scss">
.confirm-popup {
  .form {
    align-items: center;

    .text {
      display: flex;
      flex-direction: column;
      gap: $space-md;
      text-align: center;

      .title {
        font-size: $font-xl;
        font-weight: 600;
        color: var(--color-title);
      }

      .message {
        font-size: $font-sm;
        color: var(--color-description);
        line-height: 1.5;
      }
    }
  }

  .actions {
    width: 100%;
    display: flex;
    justify-content: space-between;
    gap: $space-xl;

    :deep(.button) {
      width: 100%;
    }
  }
}

@media (max-width: 768px) {
  .confirm-popup {
    .actions {
      gap: $space-lg;
    }
  }
}
</style>