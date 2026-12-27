<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <Tabs
    :tabs="tabs"
    :model-value="modelValue"
    :query-key="queryKey"
    @update:model-value="emit('update:modelValue', $event)"
  >
    <template v-for="tab in tabs" :key="tab.value" #[tab.value]>
      <slot :name="tab.value" />
    </template>
  </Tabs>
</template>

<script setup lang="ts">
import type { Tab } from "@/types"

import Tabs from "@/components/ui/tabs/Tabs.vue"

withDefaults(defineProps<{
  tabs: Tab[]
  modelValue?: string | null
  queryKey?: string
}>(), {
  modelValue: null,
  queryKey: "tab"
})

const emit = defineEmits<{
  (e: "update:modelValue", value: string): void
}>()
</script>

<style scoped lang="scss">
.tabs {
  gap: $space-xl;

  :deep(> .nav) {
    padding: $space-md;
    background-color: var(--color-block);
    border-radius: 12px;
    @include scrollbar();
  }
}

@media (max-width: 768px) {
  .tabs {
    gap: $space-md;
  }
}
</style>
