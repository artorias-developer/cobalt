<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <div class="page" v-if="hasUsersViewAccess">
    <section class="table">
      <TableUsers/>
    </section>
  </div>
  <NotFound v-else/>
</template>

<script setup lang="ts">
import { computed } from "vue"

import { useUserStore } from "@/stores"
import { PermissionEnum } from "@/types"

import TableUsers from "@/components/widgets/tables/TableUsers.vue"
import NotFound from "@/components/widgets/NotFound.vue"

const userStore = useUserStore()

/**
 * Checks the right to open this page. Without it the page shows a message instead of the content,
 * the backend refuses the data as well.
 *
 * @returns `true` if the user has {@link PermissionEnum.USERS_VIEW}.
 */
const hasUsersViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.USERS_VIEW)
)
</script>

<style scoped lang="scss">
.page {
  section {
    height: 100%;
    display: flex;
    justify-content: space-between;
    gap: $space-xl;
  }
}

@media (max-width: 768px) {
  .page {
    section {
      gap: $space-md;
    }
  }
}
</style>