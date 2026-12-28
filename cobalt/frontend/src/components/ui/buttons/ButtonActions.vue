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
import { ref } from "vue"

import type { ActionsMenuButton } from "@/types"
import { useDropdown } from "@/composables"

const props = defineProps<{
  items: ActionsMenuButton[]
}>()

const triggerRef = ref<HTMLElement | null>(null)
const menuRef = ref<HTMLElement | null>(null)

const { isOpen, style, toggle, close } = useDropdown({
  triggerRef: triggerRef,
  dropdownRef: menuRef,
  itemSelector: ".item",
  getMinimumItems: () => props.items.length,
  getHorizontalStyle: (triggerRect) => ({
    right: `${window.innerWidth - triggerRect.right}px`
  })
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