/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { createRouter, createWebHistory } from "vue-router"
import { useNotification } from "@kyvg/vue3-notification"

import { useUserStore } from "@/stores"
import { RouteEnum } from "@/types"
import { WS_URL } from "@/constants"

import PageLogin from "@/pages/PageLogin.vue"
import PageDashboard from "@/pages/PageDashboard.vue"
import PageServers from "@/pages/PageServers.vue"
import PageServer from "@/pages/PageServer.vue"
import PageUsers from "@/pages/PageUsers.vue"
import PageRoles from "@/pages/PageRoles.vue"
import PageSettings from "@/pages/PageSettings.vue"
import PageNotFound from "@/pages/PageNotFound.vue"

import type { createHttpUsersApiService, createWebSocketClient } from "@/bootstrap/factories"
import type { setupI18n } from "@/bootstrap"
import { getErrorMessage } from "@/helpers"

/**
 * Defines the application's route table, mapping URL paths
 * to their corresponding page components.
 */
const routes = [
  {
    path: "/login",
    name: RouteEnum.LOGIN,
    component: PageLogin
  },
  {
    path: "/",
    name: RouteEnum.DASHBOARD,
    component: PageDashboard
  },
  {
    path: "/servers",
    name: RouteEnum.SERVERS,
    component: PageServers
  },
  {
    path: "/servers/:game/:server_id",
    name: RouteEnum.SERVER,
    component: PageServer
  },
  {
    path: "/users",
    name: RouteEnum.USERS,
    component: PageUsers
  },
  {
    path: "/roles",
    name: RouteEnum.ROLES,
    component: PageRoles
  },
  {
    path: "/settings",
    name: RouteEnum.SETTINGS,
    component: PageSettings
  },
  {
    path: "/:pathMatch(.*)*",
    name: RouteEnum.NOT_FOUND,
    component: PageNotFound
  }
]

/**
 * Creates the router with all pages. Its base is the path the frontend was built with (`APP_BASE_URL`).
 *
 * @returns Router without the guard, see {@link setupRouterGuard}.
 */
export function setupRouterInstance() {
  return createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes
  })
}

/**
 * Prepares every page change: loads the current user when there is none and keeps the WebSocket connection open on
 * every page except the login page. It never blocks a page: when there is no valid session, the request of the user
 * fails with 401 and {@link HttpAxiosClient} opens the login page.
 *
 * @param router - Router to guard.
 * @param httpUsersApiService - Service that loads the current user.
 * @param wsClient - Client to connect and disconnect.
 * @param i18n - Translations for the error message.
 */
export function setupRouterGuard(
  router: ReturnType<typeof setupRouterInstance>,
  httpUsersApiService: ReturnType<typeof createHttpUsersApiService>,
  wsClient: ReturnType<typeof createWebSocketClient>,
  i18n: ReturnType<typeof setupI18n>
): void {
  router.beforeEach(async (to, from, next) => {
    const userStore = useUserStore()
    const { notify } = useNotification()

    if (!userStore.user && to.name !== RouteEnum.LOGIN) {
      try {
        const user = await httpUsersApiService.getMe()
        userStore.setUser(user)
      } catch (error: unknown) {
        notify({
          type: "error",
          text: getErrorMessage(error, i18n.global.t("auth.user.fetch.error"))
        })
      }
    }

    if (to.name === RouteEnum.LOGIN) {
      wsClient.disconnect()
    } else if (userStore.user && !wsClient.isConnected()) {
      wsClient.connect(WS_URL)
    }

    next()
  })
}