<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <div class="radio-list">
    <div v-if="searchable" class="search">
      <FormInput
        :placeholder="$t('common.search')"
        :model-value="localSearch"
        @update:model-value="localSearch = $event"
      />
      <ButtonGhost
        :icon="resetIcon"
        base-color="gray"
        hover-color="gray"
        :filled="true"
        align="center"
        @click="localSearch = ''"
      />
    </div>
    <div
      class="options"
      tabindex="0"
      @mousedown="handleMouseDown"
      @focus="handleFocus"
      @keydown.down.prevent="handleKeyDown"
      @keydown.up.prevent="handleKeyUp"
    >
      <div
        v-for="option in filteredOptions"
        :key="option.value"
        class="option"
        :class="{ selected: modelValue === option.value }"
        :data-label="option.title"
        :aria-label="name"
        @click="emit('update:modelValue', option.value)"
      >
        <div class="icon" v-if="option.icon">
          <img :src="option.icon" :alt="option.title" />
        </div>
        <div class="info">
          <h3>{{ option.title }}</h3>
          <p v-if="option.description">{{ option.description }}</p>
        </div>
        <div class="radio">
          <div class="dot" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, inject, onMounted, onUnmounted } from "vue"

import { FORM_KEY } from "@/constants"
import type { FormContext, RadioOption } from "@/types"

import FormInput from "@/components/ui/forms/FormInput.vue"
import ButtonGhost from "@/components/ui/buttons/ButtonGhost.vue"

import resetIcon from "@/assets/images/svg/reset.svg?raw"

const props = defineProps<{
  validationName?: string
  options: RadioOption[]
  name?: string
  modelValue?: string | number
  searchable?: boolean
  required?: boolean
}>()

const emit = defineEmits<{
  (e: "update:modelValue", value: string | number): void
}>()

const form = inject<FormContext | null>(FORM_KEY, null)

const id = Symbol()
const localSearch = ref("")
const isFocusingByMouse = ref(false)

/**
 * Remembers that the focus comes from the mouse, see {@link handleFocus}.
 */
function handleMouseDown(): void {
  isFocusingByMouse.value = true
}

/**
 * Selects the first option when the list is reached with Tab. A click selects its own option,
 * and an earlier choice is kept.
 */
function handleFocus(): void {
  if (isFocusingByMouse.value) {
    isFocusingByMouse.value = false
    return
  }
  if (props.modelValue !== undefined) return
  const first = filteredOptions.value[0]
  if (first) emit("update:modelValue", first.value)
}

/**
 * Selects the next option on arrow down. Keys pressed in the search field inside are ignored.
 *
 * @param event - Key press.
 */
function handleKeyDown(event: KeyboardEvent): void {
  if (event.target !== event.currentTarget) return
  selectNext()
}

/**
 * Selects the previous option on arrow up. Keys pressed in the search field inside are ignored.
 *
 * @param event - Key press.
 */
function handleKeyUp(event: KeyboardEvent): void {
  if (event.target !== event.currentTarget) return
  selectPrev()
}

/**
 * Selects the next visible option, after the last one the first.
 */
function selectNext(): void {
  const currentIndex = filteredOptions.value.findIndex(o => o.value === props.modelValue)
  const next = currentIndex < filteredOptions.value.length - 1 ? currentIndex + 1 : 0
  const option = filteredOptions.value[next]
  if (option) emit("update:modelValue", option.value)
}

/**
 * Selects the previous visible option, before the first one the last.
 */
function selectPrev(): void {
  const currentIndex = filteredOptions.value.findIndex(o => o.value === props.modelValue)
  const prev = currentIndex > 0 ? currentIndex - 1 : filteredOptions.value.length - 1
  const option = filteredOptions.value[prev]
  if (option) emit("update:modelValue", option.value)
}

/**
 * Applies the search field, it looks only at the titles.
 *
 * @returns Options that match, all of them without a search text.
 */
const filteredOptions = computed((): RadioOption[] =>
  localSearch.value
    ? props.options.filter(option => option.title.toLowerCase().includes(localSearch.value.toLowerCase()))
    : props.options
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
.radio-list {
  display: flex;
  flex-direction: column;
  gap: $space-xl;

  .search {
    display: flex;
    align-items: center;
    gap: $space-md;

    .button {
      flex-shrink: 0;
    }
  }

  .options {
    display: flex;
    flex-direction: column;
    gap: $space-md;

    &:focus-visible {
      outline: none;

      .option.selected {
        outline: 2px solid var(--color-red);
        outline-offset: -2px;
      }
    }

    .option {
      display: flex;
      align-items: center;
      gap: $space-xl;
      padding: $space-xl;
      border-radius: 12px;
      border: 2px solid transparent;
      background-color: var(--color-block-alt);
      cursor: pointer;
      transition: border-color 0.3s ease;

      &.selected {
        border-color: var(--color-primary);

        .radio {
          border-color: var(--color-primary);
          background-color: var(--color-primary);

          .dot {
            opacity: 1;
            transform: scale(1);
          }
        }
      }

      .icon {
        width: 40px;
        height: 40px;
        flex-shrink: 0;

        img {
          width: 100%;
          height: 100%;
          object-fit: contain;
        }
      }

      .info {
        display: flex;
        flex-direction: column;
        gap: $space-sm;

        h3 {
          font-size: $font-md;
          font-weight: 600;
          color: var(--color-title);
        }

        p {
          font-size: $font-sm;
          font-weight: 600;
          color: var(--color-description);
          line-height: unset;
        }
      }

      .radio {
        width: 20px;
        height: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-left: auto;
        border-radius: 50%;
        border: 2px solid var(--color-border);
        transition: background-color 0.3s ease, border-color 0.3s ease;
        box-sizing: border-box;
        flex-shrink: 0;

        .dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background-color: var(--color-white);
          opacity: 0;
          transform: scale(0);
          transition: opacity 0.3s ease, transform 0.3s ease;
        }
      }
    }
  }
}

@media (max-width: 768px) {
  .radio-list {
    gap: $space-lg;

    .options {
      .option {
        gap: $space-lg;
        padding: $space-lg;
      }
    }
  }
}
</style>