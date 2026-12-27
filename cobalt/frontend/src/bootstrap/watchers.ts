/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { watch } from "vue"
import { notify } from "@kyvg/vue3-notification"
import type { Composer } from "vue-i18n"

import { useUserStore } from "@/stores"
import { CookieEnum, LanguageEnum, RoleEventEnum, RouteEnum } from "@/types"
import type { RoleEntity, WsMessageEntity } from "@/types"

import type { createWebSocketClient, createLocaleHelper } from "@/bootstrap/factories"
import type { setupI18n, setupRouterInstance } from "@/bootstrap"

/**
 * Applies the theme from the user settings to the page (`data-theme`) and follows its changes.
 * The last theme stays after signing out.
 */
export function setupThemeWatch(): void {
  const userStore = useUserStore()

  watch(
    () => userStore.user?.settings?.theme,
    (theme) => {
      if (theme) document.documentElement.setAttribute("data-theme", theme)
    },
    { immediate: true }
  )
}

/**
 * Applies the language from the user settings to the texts and the page (`lang`) and follows its changes. Before the
 * sign-in the language comes from the cookie of the last user, so the login page is in the right language too.
 *
 * @param i18n - Translations to switch.
 */
export function setupLanguageWatch(i18n: ReturnType<typeof setupI18n>): void {
  const userStore = useUserStore()

  watch(
    () => userStore.user?.settings?.language,
    (language) => {
      const cookieMatch = document.cookie.match(
        new RegExp(`(?:^|; )${CookieEnum.LANGUAGE_KEY}=([^;]*)`)
      )
      const resolvedLanguage = language ?? (cookieMatch?.[1] ? decodeURIComponent(cookieMatch[1]) : undefined)

      if (resolvedLanguage) {
        (i18n.global as unknown as Composer).locale.value = resolvedLanguage as LanguageEnum
        document.documentElement.setAttribute("lang", resolvedLanguage)
      }
    },
    { immediate: true }
  )
}

/**
 * Applies the timezone from the user settings and follows its changes.
 *
 * @param localeHelper - Helper that formats the dates.
 */
export function setupTimezoneWatch(localeHelper: ReturnType<typeof createLocaleHelper>): void {
  const userStore = useUserStore()

  watch(
    () => userStore.user?.settings?.timezone,
    (timezone) => {
      if (timezone) localeHelper.setTimezone(timezone)
    },
    { immediate: true }
  )
}

/**
 * Keeps the permissions of the current user up to date: the server reports a changed role and a role change of the
 * user, and the buttons and pages follow at once without a reload.
 *
 * @param wsClient - Client that receives the events.
 */
export function setupRoleUpdateWatch(wsClient: ReturnType<typeof createWebSocketClient>): void {
  const userStore = useUserStore()

  /**
   * Stores the new role of the current user.
   *
   * @param event - Message with the role.
   */
  const onRoleUpdate = (event: WsMessageEntity<RoleEntity>) => userStore.setUserRole(event.data)

  wsClient.listen(RoleEventEnum.ROLE_UPDATE, onRoleUpdate)
  wsClient.listen(RoleEventEnum.USER_ROLE_UPDATE, onRoleUpdate)
}

/**
 * Opens the login page when the server ends the session (new password, deleted user, logout in another tab).
 * On the login page nothing happens.
 *
 * @param wsClient - Client that reports the end of the session, see {@link IWsClient.onSessionExpired}.
 * @param router - Router that opens the login page.
 * @param t - Translation function for the notification.
 */
export function setupSessionExpiredWatch(
  wsClient: ReturnType<typeof createWebSocketClient>,
  router: ReturnType<typeof setupRouterInstance>,
  t: (key: string) => string
): void {
  const userStore = useUserStore()

  wsClient.onSessionExpired(() => {
    if (router.currentRoute.value.name === RouteEnum.LOGIN) return

    notify({
      type: "error",
      text: t("auth.session.fetch.error")
    })

    userStore.clearUser()
    router.push({ name: RouteEnum.LOGIN })
  })
}
