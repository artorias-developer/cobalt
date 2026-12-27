<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <div ref="triggerRef" class="actions-button">
    <button class="trigger" @click="toggle">
      <span class="dots">•••</span>
    </button>
    <Teleport to="body">
      <Transition name="actions-button">
        <div
          v-if="isOpen"
          ref="menuRef"
          class="actions-button-items"
          :style="style"
        >
          <button
            v-for="item in items"
            :key="item.label"
            class="item"
            :class="{ danger: item.danger }"
            :name="item.name"
            @click="item.action(); close()"
          >
            <span class="icon" v-html="item.icon" />
            <span>{{ item.label }}</span>
          </button>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, onUnmounted } from "vue"

import type { ActionsMenuButton } from "@/types"

const MENU_MOBILE_BREAKPOINT = 768
const MENU_OFFSET_MOBILE = 10
const MENU_OFFSET_DESKTOP = 20
const MENU_GAP = 10

const props = defineProps<{
  items: ActionsMenuButton[]
}>()

const isOpen = ref(false)
const triggerRef = ref<HTMLElement | null>(null)
const menuRef = ref<HTMLElement | null>(null)
const style = ref<Record<string, string>>({})

/**
 * Opens the menu, or closes it if it is open.
 */
function toggle(): void {
  isOpen.value = !isOpen.value
}

/**
 * Closes the menu.
 */
function close(): void {
  isOpen.value = false
}

/**
 * Closes the menu after a click next to it.
 *
 * @param event - Click anywhere on the page.
 */
function handleClickOutside(event: MouseEvent): void {
  const target = event.target as Node

  if (
    triggerRef.value &&
    !triggerRef.value.contains(target) &&
    !(menuRef.value && menuRef.value.contains(target))
  ) {
    close()
  }
}

/**
 * Closes the open menu on Escape. It listens in the capture phase and stops the event, so it runs before
 * {@link Popup} and the popup around the menu stays open.
 *
 * @param event - Key press anywhere on the page.
 */
function handleEscape(event: KeyboardEvent): void {
  if (event.key !== "Escape" || !isOpen.value) return

  event.stopPropagation()
  close()
}

/**
 * Computes menu position when it opens, opening upward if there is
 * insufficient space below.
 *
 * @param value - Whether the menu is opening or closing.
 */
watch(isOpen, async (value: boolean): Promise<void> => {
  if (!value || !triggerRef.value || !menuRef.value) return

  const rect = triggerRef.value.getBoundingClientRect()
  const offset = window.innerWidth <= MENU_MOBILE_BREAKPOINT ? MENU_OFFSET_MOBILE : MENU_OFFSET_DESKTOP
  const item = menuRef.value.querySelector(".item") as HTMLElement | null
  const itemHeight = item?.getBoundingClientRect().height ?? 0
  const minItemsHeight = itemHeight * props.items.length

  const spaceBelow = window.innerHeight - rect.bottom - MENU_GAP - offset
  const spaceAbove = rect.top - MENU_GAP - offset
  const openUp = spaceBelow < minItemsHeight && spaceAbove > spaceBelow

  style.value = {
    position: "fixed",
    zIndex: "1000",
    right: `${window.innerWidth - rect.right}px`,
    ...(openUp
        ? {
          bottom: `${window.innerHeight - rect.top + MENU_GAP}px`,
          maxHeight: `${spaceAbove}px`,
        }
        : {
          top: `${rect.bottom + MENU_GAP}px`,
          maxHeight: `${spaceBelow}px`,
        }
    ),
  }
}, { flush: "post" })

onMounted(() => {
  document.addEventListener("click", handleClickOutside)
  document.addEventListener("keydown", handleEscape, { capture: true })
})

onUnmounted(() => {
  document.removeEventListener("click", handleClickOutside)
  document.removeEventListener("keydown", handleEscape, { capture: true })
})
</script>

<style scoped lang="scss">
.actions-button {
  position: relative;

  .trigger {
    background: transparent;
    border: none;
    cursor: pointer;
    color: var(--color-description);

    .dots {
      font-size: $font-md;
    }
  }
}
</style>

<style lang="scss">
.actions-button-items {
  background-color: var(--color-block-alt);
  border: 1px solid var(--color-border-alt);
  box-shadow: var(--shadow-soft);
  border-radius: 6px;
  min-width: 160px;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
  @include scrollbar();

  .item {
    width: 100%;
    display: flex;
    align-items: center;
    gap: $space-md;
    padding: $space-md;
    background: none;
    border: none;
    cursor: pointer;
    color: var(--color-description);
    font-size: $font-sm;
    text-align: left;
    transition: background-color 0.3s;

    &:hover {
      background-color: var(--color-block);
    }

    &.danger {
      color: var(--color-red);
    }

    .icon {
      display: flex;
      align-items: center;
      flex-shrink: 0;

      svg {
        width: 14px;
        height: 14px;
      }
    }
  }
}

.actions-button-enter-active,
.actions-button-leave-active {
  transition: opacity 0.3s ease;
}

.actions-button-enter-from,
.actions-button-leave-to {
  opacity: 0;
}
</style>