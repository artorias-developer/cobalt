<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <div class="page">
    <Block class="login" padded gapped>
      <ul class="header">
        <li class="image">
          <div class="icon">
            <img :src="logoIcon" alt="Logo"/>
          </div>
        </li>
      </ul>
      <Form
        id="login-form"
        ref="loginForm"
        class="form"
        :on-submit="() => loginForm?.validate() && handleLogin()"
      >
        <FormInput
          v-model="login"
          :validationName="$t('login.login.label')"
          :label="$t('login.login.label')"
          :placeholder="$t('login.login.placeholder')"
          name="login"
          :required="true"
        />
        <FormInput
          v-model="password"
          :validationName="$t('login.password.label')"
          :label="$t('login.password.label')"
          :placeholder="$t('login.password.placeholder')"
          name="password"
          type="password"
          :required="true"
        />
      </Form>
      <div class="actions">
        <ButtonSolid
          submit
          form="login-form"
          :text="$t('login.signIn.label')"
          color="blue"
          name="sign-in"
          :is-loading="isLogin"
        />
      </div>
    </Block>
  </div>
</template>

<script setup lang="ts">
import { ref, inject } from "vue"
import { useI18n } from "vue-i18n"
import { useRouter } from "vue-router"
import { useNotification } from "@kyvg/vue3-notification"

import { useUserStore } from "@/stores"
import { HTTP_AUTH_API_SERVICE_KEY, HTTP_USERS_API_SERVICE_KEY } from "@/constants"
import { RouteEnum } from "@/types"
import { getErrorMessage, getErrorStatus } from "@/helpers"

import Block from "@/components/ui/Block.vue"
import FormInput from "@/components/ui/forms/FormInput.vue"
import ButtonSolid from "@/components/ui/buttons/ButtonSolid.vue"
import Form from "@/components/ui/forms/Form.vue"

import logoIcon from "@/assets/images/svg/logo-full.svg"

/**
 * HTTP status of a sign-in attempt rejected by the rate limit.
 */
const TOO_MANY_REQUESTS_STATUS = 429

const httpAuthApiService = inject(HTTP_AUTH_API_SERVICE_KEY)!
const httpUsersApiService = inject(HTTP_USERS_API_SERVICE_KEY)!
const userStore = useUserStore()
const router = useRouter()
const { notify } = useNotification()
const { t } = useI18n()

const loginForm = ref<InstanceType<typeof Form> | null>(null)
const login = ref<string>("")
const password = ref<string>("")
const isLogin = ref<boolean>(false)

/**
 * Signs the user in, loads the user with the settings and opens the dashboard. Too many attempts are stopped
 * by nginx (429), they get an own message because nginx sends no translated text.
 */
async function handleLogin(): Promise<void> {
  if (isLogin.value) return

  isLogin.value = true

  try {
    await httpAuthApiService.login({
      login: login.value,
      password: password.value
    })

    const user = await httpUsersApiService.getMe()
    userStore.setUser(user)

    await router.push({
      name: RouteEnum.DASHBOARD
    })
  } catch (error: unknown) {
    // The limit is answered by nginx, without a translated message.
    const fallbackText = getErrorStatus(error) === TOO_MANY_REQUESTS_STATUS
      ? t("login.signIn.tooManyAttempts")
      : t("login.signIn.error")

    notify({
      type: "error",
      text: getErrorMessage(error, fallbackText)
    })
  } finally {
    isLogin.value = false
  }
}
</script>

<style scoped lang="scss">
.page {
  width: 100%;
  height: 100vh;
  height: 100dvh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: $space-xl;
  box-sizing: border-box;

  .login {
    max-width: 420px;

    .header {
      display: flex;
      justify-content: center;
      align-items: center;
      gap: $space-sm;

      .image {
        .icon {
          display: flex;
          align-items: center;
          width: 100px;

          img {
            width: 100%;
            height: 100%;
          }
        }
      }
    }

    .actions {
      display: flex;
      flex-direction: column;

      .button {
        width: 100%;
      }
    }
  }
}

@media (max-width: 768px) {
  .page {
    padding: $space-md;

    .login {
      .header {
        .image {
          .icon {
            width: 90px;
          }
        }
      }
    }
  }
}
</style>