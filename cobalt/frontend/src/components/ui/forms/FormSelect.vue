<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <div class="select-wrapper">
    <FormFieldLabel
      v-if="label"
      :text="label"
      :required="required"
    />
    <div
      ref="selectRef"
      class="select"
      :class="{
        open: isOpen,
        disabled
      }"
      :aria-label="name"
    >
      <div
        class="trigger"
        tabindex="0"
        @click="toggle"
        @keydown.tab="close"
        @keydown.down.prevent="selectNext"
        @keydown.up.prevent="selectPrev"
      >
        <div class="content">
          <div
            v-if="selectedOption?.icon"
            class="icon"
            v-html="selectedOption.icon"
          />
          <span class="value" :class="{ placeholder: !modelValue }">
            {{ selectedLabel ?? placeholder ?? $t('common.select') }}
          </span>
        </div>
        <div class="arrow" />
      </div>
    </div>
    <Teleport to="body">
      <Transition name="dropdown">
        <div
          v-if="isOpen"
          ref="dropdownRef"
          class="select-dropdown"
          :style="style"
        >
          <div
            v-for="option in options"
            :key="option.value"
            class="option"
            @click="select(option)"
          >
            <div
              v-if="option.icon"
              class="icon"
              v-html="option.icon"
            />
              <span
                class="value"
                :class="{ selected: modelValue === option.value }"
                :aria-label="String(option.value)"
              >
                {{ option.label }}
              </span>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, inject, onMounted, onUnmounted } from "vue"

import { FORM_KEY } from "@/constants"
import type { FormContext, SelectOption } from "@/types"
import { useDropdown } from "@/composables"

import FormFieldLabel from "@/components/ui/forms/FormFieldLabel.vue"

const props = defineProps<{
  validationName?: string
  modelValue?: string | number
  options: SelectOption[]
  name?: string
  placeholder?: string
  disabled?: boolean
  label?: string
  required?: boolean
}>()

const emit = defineEmits<{
  (e: "update:modelValue", value: string | number): void
}>()

const form = inject<FormContext | null>(FORM_KEY, null)

const id = Symbol()
const selectRef = ref<HTMLElement | null>(null)
const dropdownRef = ref<HTMLElement | null>(null)

const DROPDOWN_MIN_ITEMS = 4

const { isOpen, style, toggle: toggleDropdown, close } = useDropdown({
  triggerRef: selectRef,
  dropdownRef: dropdownRef,
  itemSelector: ".option",
  getMinimumItems: () => DROPDOWN_MIN_ITEMS,
  getHorizontalStyle: (triggerRect) => ({
    width: `${triggerRect.width}px`,
    left: `${triggerRect.left}px`
  })
})

/**
 * Opens the list, or closes it if it is open. A disabled field does not react.
 */
function toggle(): void {
  if (props.disabled) return
  toggleDropdown()
}

/**
 * Chooses an option and closes the list.
 *
 * @param option - Chosen option.
 */
function select(option: SelectOption): void {
  emit("update:modelValue", option.value)
  close()
}

/**
 * Chooses the next option with the keyboard without opening the list, after the last one the first.
 */
function selectNext(): void {
  if (props.disabled || props.options.length === 0) return
  const currentIndex = props.options.findIndex(option => option.value === props.modelValue)
  const next = currentIndex < props.options.length - 1 ? currentIndex + 1 : 0
  const option = props.options[next]
  if (option) emit("update:modelValue", option.value)
}

/**
 * Chooses the previous option with the keyboard without opening the list, before the first one the last.
 */
function selectPrev(): void {
  if (props.disabled || props.options.length === 0) return
  const currentIndex = props.options.findIndex(option => option.value === props.modelValue)
  const prev = currentIndex > 0 ? currentIndex - 1 : props.options.length - 1
  const option = props.options[prev]
  if (option) emit("update:modelValue", option.value)
}

/**
 * Finds the chosen option.
 *
 * @returns The option, or `undefined` if nothing is chosen or it is not in the list any more.
 */
const selectedOption = computed((): SelectOption | undefined =>
  props.options.find(option => option.value === props.modelValue)
)

/**
 * Gets the text shown in the closed field.
 *
 * @returns Label, or `undefined` to show the placeholder.
 */
const selectedLabel = computed((): string | undefined =>
  selectedOption.value?.label
)

onMounted(() => {
  if (props.required && props.validationName && form) {
    form.register(id, {
      name: props.validationName,
      getValue: () => props.modelValue
    })
  }
})

onUnmounted(() => {
  form?.unregister(id)
})
</script>

<style scoped lang="scss">
.select-wrapper {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: $space-sm;

  .select {
    position: relative;
    width: 100%;

    &.disabled {
      opacity: 0.5;
      pointer-events: none;
    }

    &.open {
      .trigger {
        border-color: var(--color-primary);
      }

      .arrow {
        transform: rotate(180deg);
      }
    }

    .trigger {
      width: 100%;
      height: 40px;
      padding: 0 $space-lg;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: $space-md;
      background-color: transparent;
      border: 2px solid var(--color-border);
      border-radius: 8px;
      cursor: pointer;
      box-sizing: border-box;
      transition: border-color 0.3s ease;

      &:focus {
        outline: none;
        border-color: var(--color-primary);
      }

      .content {
        display: flex;
        align-items: center;
        gap: $space-md;
        overflow: hidden;

        .icon {
          width: 18px;
          height: 18px;

          :deep(svg) {
            width: 100%;
            height: 100%;
            object-fit: contain;
          }
        }

        .value {
          font-size: $font-md;
          font-weight: 600;
          color: var(--color-description);
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
          line-height: normal;

          &.placeholder {
            color: var(--color-description);
          }
        }
      }

      .arrow {
        width: 11px;
        height: 7px;
        flex-shrink: 0;
        background-color: var(--color-description);
        -webkit-mask-image: url("@/assets/images/svg/angle-down.svg");
        mask-image: url("@/assets/images/svg/angle-down.svg");
        mask-repeat: no-repeat;
        mask-size: contain;
        transition: transform 0.3s ease;
      }
    }
  }
}

@media (max-width: 768px) {
  .select-wrapper {
    .select {
      .trigger {
        height: 36px;

        .content {
          .icon {
            width: 16px;
            height: 16px;
          }

          .value {
            font-size: $font-sm;
          }
        }
      }
    }
  }
}
</style>

<style lang="scss">
.select-dropdown {
  background-color: var(--color-block-alt);
  border-radius: 8px;
  overflow-y: auto;
  @include scrollbar();
  border: 1px solid var(--color-border-alt);
  box-shadow: var(--shadow-soft);

  .option {
    padding: $space-md $space-lg;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: $space-md;
    transition: background-color 0.3s ease, color 0.3s ease;

    &:hover {
      background-color: var(--color-block);
    }

    .icon {
      width: 18px;
      height: 18px;

      svg {
        width: 100%;
        height: 100%;
        object-fit: contain;
      }
    }

    .value {
      font-size: $font-md;
      font-weight: 600;
      color: var(--color-description);

      &.selected {
        color: var(--color-title);
      }
    }
  }
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition: opacity 0.3s ease;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
}

@media (max-width: 768px) {
  .select-dropdown {
    .option {
      .icon {
        width: 16px;
        height: 16px;
      }

      .value {
        font-size: $font-sm;
      }
    }
  }
}
</style>