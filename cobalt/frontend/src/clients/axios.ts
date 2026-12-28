/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import axios, { AxiosError } from "axios"
import { notify } from "@kyvg/vue3-notification"
import type { AxiosInstance, AxiosRequestConfig, AxiosResponse } from "axios"
import type { Router } from "vue-router"

import { RouteEnum } from "@/types"
import type { IHttpClient } from "@/contracts"
import { getErrorMessage } from "@/helpers"

const DOWNLOAD_FRAME_LIFETIME_MS = 10 * 60 * 1000

declare module "axios" {
  export interface AxiosRequestConfig {
    /**
     * When true, a 401 response is not handled globally (no notification,
     * no redirect to login, no endless pending promise): the error is
     * rejected to the caller as usual.
     */
    skipAuthHandling?: boolean
  }
}

/**
 * {@link IHttpClient} built on axios. It sends the session cookie and the timezone of the browser with every request
 * and opens the login page when the session is no longer valid.
 */
export class HttpAxiosClient implements IHttpClient {
  private client: AxiosInstance
  private router: Router
  private t: (key: string) => string
  private isRedirecting = false
  private downloadNumber = 0
  private timezone: string

  /**
   * Creates a new HttpAxiosClient instance with configured axios client.
   *
   * @param router - Router instance used for auth redirects.
   * @param t - Translation function used for error notifications.
   * @param baseURL - Base URL for all API requests (default: empty string)
   */
  constructor(router: Router, t: (key: string) => string, baseURL?: string) {
    this.router = router
    this.t = t
    this.timezone = Intl.DateTimeFormat().resolvedOptions().timeZone

    this.client = axios.create({
      baseURL,
      timeout: 0,
      withCredentials: true,
      headers: {
        "Content-Type": "application/json"
      }
    })

    this.setupInterceptors()
  }

  /**
   * Adds the common handling of requests and responses. A request answered with 401 never settles: the login page is
   * already opening, and the component that sent it must not show an error of its own on top. Requests with
   * `skipAuthHandling` are not touched, their caller gets the error.
   */
  private setupInterceptors(): void {
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        if (error.config?.skipAuthHandling) {
          return Promise.reject(error)
        }

        this.handleError(error)

        if (error.response?.status === 401) {
          return new Promise(() => {
          })
        }

        return Promise.reject(error)
      }
    )

    this.client.interceptors.request.use((config) => {
      config.headers.set("X-Timezone", this.timezone)
      return config
    })
  }

  /**
   * Reacts to a failed request before its caller sees the error. On 401 it shows a notification and opens the login
   * page, once even if several requests fail together. Other errors are left to the caller, see {@link getErrorMessage}.
   *
   * @param error - Error of the request.
   */
  private handleError(error: AxiosError): void {
    if (!error.response) {
      console.error("Network error:", error.message)
      return
    }

    const status = error.response.status

    if (status === 401) {
      notify({
        type: "error",
        text: getErrorMessage(error, this.t("auth.session.fetch.error"))
      })

      if (this.router.currentRoute.value.name !== RouteEnum.LOGIN && !this.isRedirecting) {
        this.isRedirecting = true
        this.router.push({name: RouteEnum.LOGIN}).finally(() => {
          this.isRedirecting = false
        })
      }
    }
  }

  /** {@inheritDoc IHttpClient.get} */
  async get<T = unknown>(url: string, config?: AxiosRequestConfig): Promise<T> {
    const response: AxiosResponse<T> = await this.client.get(url, config)
    return response.data
  }

  /** {@inheritDoc IHttpClient.post} */
  async post<T = unknown>(url: string, data?: unknown, config?: AxiosRequestConfig): Promise<T> {
    const response: AxiosResponse<T> = await this.client.post(url, data, config)
    return response.data
  }

  /** {@inheritDoc IHttpClient.put} */
  async put<T = unknown>(url: string, data?: unknown, config?: AxiosRequestConfig): Promise<T> {
    const response: AxiosResponse<T> = await this.client.put(url, data, config)
    return response.data
  }

  /** {@inheritDoc IHttpClient.patch} */
  async patch<T = unknown>(url: string, data?: unknown, config?: AxiosRequestConfig): Promise<T> {
    const response: AxiosResponse<T> = await this.client.patch(url, data, config)
    return response.data
  }

  /** {@inheritDoc IHttpClient.delete} */
  async delete<T = unknown>(url: string, config?: AxiosRequestConfig): Promise<T> {
    const response: AxiosResponse<T> = await this.client.delete(url, config)
    return response.data
  }

  /** {@inheritDoc IHttpClient.download} */
  download(url: string, fields: Record<string, string[]>, onError: (message: string | null) => void): void {
    // An error page opens in the hidden frame and not in place of the dashboard.
    const frame = document.createElement("iframe")
    frame.name = `download-${++this.downloadNumber}`
    frame.hidden = true
    document.body.appendChild(frame)

    const form = document.createElement("form")
    form.method = "POST"
    form.action = this.client.getUri({ url })
    form.target = frame.name
    form.hidden = true

    for (const [name, values] of Object.entries(fields)) {
      for (const value of values) {
        const input = document.createElement("input")
        input.type = "hidden"
        input.name = name
        input.value = value
        form.appendChild(input)
      }
    }

    // A frame that shows a page has got an error: a download leaves it empty.
    frame.addEventListener("load", () => {
      const message = this.readFrameMessage(frame)
      if (message === undefined) return

      frame.remove()
      onError(message)
    })

    document.body.appendChild(form)
    form.submit()
    form.remove()

    // Not at once: the frame is needed until the server starts to answer.
    setTimeout(() => frame.remove(), DOWNLOAD_FRAME_LIFETIME_MS)
  }

  /**
   * Reads the error the server has answered a download with.
   *
   * @param frame - Frame of {@link HttpAxiosClient.download}.
   * @returns The message, `null` if it cannot be read, `undefined` if the frame is still empty.
   */
  private readFrameMessage(frame: HTMLIFrameElement): string | null | undefined {
    try {
      if (frame.contentWindow?.location.href === "about:blank") return undefined

      const message: unknown = JSON.parse(frame.contentDocument?.body.textContent ?? "")?.message

      return typeof message === "string" ? message : null
    } catch {
      // The page of a proxy, or a viewer of the browser that cannot be read.
      return null
    }
  }
}
