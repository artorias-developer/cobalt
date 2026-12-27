<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <nav class="menu" :class="{ open }">
    <ul class="header">
      <li class="image">
        <div class="icon">
          <img :src="logoIcon" alt="Logo"/>
        </div>
      </li>
      <li class="text">
        <h2>Cobalt</h2>
        <p>created by Artorias</p>
      </li>
    </ul>
    <div class="group general-menu">
      <h3>{{ $t('nav.menu.general') }}</h3>
      <ul class="items">
        <template v-for="button in generalButtons" :key="button.text">
          <li class="item" v-if="button.isVisible">
            <RouteGhost
              :icon="button.icon"
              :text="button.text"
              :base-color="button.baseColor"
              :hover-color="button.hoverColor"
              :to="button.url"
              :name="button.name"
              @click="emit('close')"
            />
          </li>
        </template>
      </ul>
    </div>
    <div class="group banners">
      <BannerSources/>
      <BannerSupport/>
    </div>
    <div class="group other-menu">
      <h3>{{ $t('nav.menu.other') }}</h3>
      <ul class="items">
        <li class="item" v-for="button in otherButtons" :key="button.text">
          <LinkGhost
            v-if="button.type === 'a'"
            :icon="button.icon"
            :text="button.text"
            :base-color="button.baseColor"
            :hover-color="button.hoverColor"
            :href="button.url"
            :target="button.external ? '_blank' : undefined"
            :name="button.name"
          />
          <ButtonGhost
            v-else-if="button.type === 'button'"
            :icon="button.icon"
            :text="button.text"
            :base-color="button.baseColor"
            :hover-color="button.hoverColor"
            :name="button.name"
            @click="button.action"
          />
        </li>
      </ul>
    </div>
  </nav>
  <div v-if="open" class="overlay" @click="emit('close')"/>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { computed, inject } from "vue"
import { useRouter } from "vue-router"
import { useNotification } from "@kyvg/vue3-notification"

import { useUserStore } from "@/stores"
import { HTTP_AUTH_API_SERVICE_KEY, WS_CLIENT_KEY, WS_URL } from "@/constants"
import {
  type RouteMenuButton,
  type LinkMenuButton,
  type ActionMenuButton,
  PermissionEnum,
  RouteEnum
} from "@/types"
import { getErrorMessage } from "@/helpers"

import ButtonGhost from "@/components/ui/buttons/ButtonGhost.vue"
import RouteGhost from "@/components/ui/routes/RouteGhost.vue"
import LinkGhost from "@/components/ui/links/LinkGhost.vue"
import BannerSources from "@/components/widgets/banners/BannerSources.vue"
import BannerSupport from "@/components/widgets/banners/BannerSupport.vue"

import logoIcon from "@/assets/images/svg/logo.svg"
import dashboardIcon from "@/assets/images/svg/dashboard.svg?raw"
import serversIcon from "@/assets/images/svg/servers.svg?raw"
import usersIcon from "@/assets/images/svg/users.svg?raw"
import rolesIcon from "@/assets/images/svg/roles.svg?raw"
import settingsIcon from "@/assets/images/svg/settings.svg?raw"
import helpIcon from "@/assets/images/svg/help.svg?raw"
import logoutIcon from "@/assets/images/svg/logout.svg?raw"

defineProps<{
  open: boolean
}>()

const emit = defineEmits<{
  (e: "close"): void
}>()

const httpAuthApiService = inject(HTTP_AUTH_API_SERVICE_KEY)!
const wsClient = inject(WS_CLIENT_KEY)!
const userStore = useUserStore()
const { notify } = useNotification()
const { t } = useI18n()
const router = useRouter()

/**
 * Links to the pages of the dashboard. A page the user may not open has no link.
 *
 * @returns Buttons for {@link RouteGhost}.
 */
const generalButtons = computed((): Array<RouteMenuButton> => [
  {
    type: "router-link",
    text: t("nav.menu.dashboard"),
    url: "/",
    icon: dashboardIcon,
    baseColor: "gray",
    hoverColor: "blue",
    name: "dashboard",
    isVisible: hasDashboardViewAccess.value
  },
  {
    type: "router-link",
    text: t("nav.menu.servers"),
    url: "/servers",
    icon: serversIcon,
    baseColor: "gray",
    hoverColor: "blue",
    name: "servers",
    isVisible: hasServersViewAccess.value
  },
  {
    type: "router-link",
    text: t("nav.menu.users"),
    url: "/users",
    icon: usersIcon,
    baseColor: "gray",
    hoverColor: "blue",
    name: "users",
    isVisible: hasUsersViewAccess.value
  },
  {
    type: "router-link",
    text: t("nav.menu.roles"),
    url: "/roles",
    icon: rolesIcon,
    baseColor: "gray",
    hoverColor: "blue",
    name: "roles",
    isVisible: hasRolesViewAccess.value
  },
  {
    type: "router-link",
    text: t("nav.menu.settings"),
    url: "/settings",
    icon: settingsIcon,
    baseColor: "gray",
    hoverColor: "blue",
    name: "settings",
    isVisible: userStore.user !== null
  }
])

/**
 * Links to other sites and the sign-out button.
 *
 * @returns Buttons of both kinds, `type` tells which one it is.
 */
const otherButtons = computed((): Array<LinkMenuButton | ActionMenuButton> => [
  {
    type: "a",
    text: t("nav.menu.help"),
    url: "https://github.com/artorias-developer/cobalt/discussions/categories/help",
    icon: helpIcon,
    baseColor: "gray",
    hoverColor: "blue",
    external: true,
    name: "help"
  },
  {
    type: "button",
    text: t("nav.menu.logout.label"),
    icon: logoutIcon,
    baseColor: "gray",
    hoverColor: "red",
    name: "logout",
    action: handleLogout
  }
])

/**
 * Ends the session, forgets the user and opens the login page.
 */
async function handleLogout(): Promise<void> {
  try {
    // First: the server closes the connections of this session, which must not look like an expired session here.
    wsClient.disconnect()

    await httpAuthApiService.logout()
    userStore.clearUser()

    await router.push({
      name: RouteEnum.LOGIN
    })
  } catch (error: unknown) {
    wsClient.connect(WS_URL)

    notify({
      type: "error",
      text: getErrorMessage(error, t("nav.menu.logout.error"))
    })
  }
}

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.DASHBOARD_VIEW}.
 */
const hasDashboardViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.DASHBOARD_VIEW)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.SERVERS_VIEW}.
 */
const hasServersViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.SERVERS_VIEW)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.USERS_VIEW}.
 */
const hasUsersViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.USERS_VIEW)
)

/**
 * Checks the right to use it.
 *
 * @returns `true` if the user has {@link PermissionEnum.ROLES_VIEW}.
 */
const hasRolesViewAccess = computed((): boolean =>
  userStore.hasPermission(PermissionEnum.ROLES_VIEW)
)
</script>

<style scoped lang="scss">
.menu {
  width: 100%;
  height: 100%;
  max-width: 276px;
  display: flex;
  flex-direction: column;
  gap: $space-xl;
  padding: $space-xl;
  border-right: 1px solid var(--color-border-alt);
  overflow-y: auto;
  @include scrollbar-hidden();
  box-sizing: border-box;

  .header {
    height: 60px;
    display: flex;
    align-items: center;
    gap: $space-md;
    padding: 0 $space-md;

    .image {
      .icon {
        width: 30px;
        height: 30px;

        img {
          width: 100%;
          height: 100%;
        }
      }
    }

    .text {
      display: flex;
      flex-direction: column;
      gap: $space-sm;

      h2 {
        font-size: $font-xxl;
        font-weight: 700;
        color: var(--color-title);
        line-height: 1;
      }

      p {
        font-size: $font-sm;
        font-weight: 600;
        color: var(--color-description);
        line-height: 1;
        text-wrap: nowrap;
      }
    }
  }

  .group {
    h3 {
      font-size: $font-xs;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--color-description);
      padding-left: $space-md;
      margin-bottom: $space-md;
    }

    .items {
      display: flex;
      flex-direction: column;
      gap: $space-md;

      .item {
        .button {
          width: 100%;
        }
      }
    }

    &.banners {
      display: flex;
      flex-direction: column;
      gap: $space-md;
    }

    &.other-menu {
      margin-top: auto;
    }
  }
}

.overlay {
  display: none;
}

@media (max-width: 1024px) {
  .menu {
    position: fixed;
    top: 0;
    left: 0;
    height: 100vh;
    height: 100dvh;
    z-index: 100;
    transform: translateX(-100%);
    transition: transform 0.3s ease;
    background-color: var(--color-background);

    &.open {
      transform: translateX(0);
    }
  }

  .overlay {
    display: block;
    position: fixed;
    inset: 0;
    z-index: 99;
    background-color: rgba(0, 0, 0, 0.5);
  }
}

@media (max-width: 768px) {
  .menu {
    gap: $space-lg;
    padding: $space-lg;
  }
}
</style>