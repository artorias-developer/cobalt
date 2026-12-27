<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <Teleport to="body">
    <Transition :name="isAnimated ? 'popup' : ''">
      <div v-if="isOpen" class="overlay" @click.self="close()">
        <Block class="popup" padded gapped :class="[$attrs.class, { adaptive }]">
          <slot name="content" :close="close" />
        </Block>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from "vue"

import Block from "@/components/ui/Block.vue"

defineOptions({
  inheritAttrs: false
})

withDefaults(defineProps<{
  adaptive?: boolean
}>(), {
  adaptive: false
})

const emit = defineEmits<{
  (e: "before-close"): void
}>()

defineExpose({
  open,
  close
})

const isOpen = ref(false)
const isAnimated = ref(true)

/**
 * Shows the popup.
 *
 * @param animated - `false` to show it at once, for example when one popup replaces another.
 */
function open(animated: boolean = true): void {
  isAnimated.value = animated
  isOpen.value = true
}

/**
 * Hides the popup. The `before-close` event comes first, so the parent can still read its content;
 * a popup that is already hidden sends nothing.
 *
 * @param animated - `false` to hide it at once.
 */
function close(animated: boolean = true): void {
  if (!isOpen.value) return

  emit("before-close")
  isAnimated.value = animated
  isOpen.value = false
}

/**
 * Closes the popup on Escape. An open {@link FormSelect} or {@link ButtonActions} inside handles the key
 * first and does not let it through.
 *
 * @param event - Key press anywhere on the page.
 */
function handleKeydown(event: KeyboardEvent): void {
  if (event.key === "Escape" && isOpen.value) {
    close()
  }
}

onMounted(() => {
  document.addEventListener("keydown", handleKeydown)
})

onUnmounted(() => {
  document.removeEventListener("keydown", handleKeydown)
})
</script>

<style scoped lang="scss">
.overlay {
  position: fixed;
  inset: 0;
  z-index: 100;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  background-color: rgba(0, 0, 0, 0.5);
  overflow-y: auto;
  @include scrollbar-hidden();
  padding: $space-xl;
  box-sizing: border-box;

  .popup {
    display: flex;
    flex-direction: column;
    width: 100%;
    height: 700px;
    max-width: 485px;
    margin: auto;

    &.adaptive {
      height: auto;
      max-height: 700px;
    }
  }
}

.popup-enter-active,
.popup-leave-active {
  transition: opacity 0.3s ease;
}

.popup-enter-from,
.popup-leave-to {
  opacity: 0;
}

@media (max-width: 768px) {
  .overlay {
    padding: $space-md;

    .popup {
      height: 100%;

      &.adaptive {
        height: auto;
        max-height: 700px;
      }
    }
  }
}
</style>