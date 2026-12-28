/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * HTTP client the API services are built on. The services depend on this interface and not on a library,
 * so the library can be replaced in one place. Implemented by {@link HttpAxiosClient}.
 */
export interface IHttpClient {
  /**
   * Performs a GET request.
   *
   * @param url - Path of the endpoint, starting with `/api`.
   * @param config - Extra request options, for example `params` with the query parameters.
   * @returns Body of the response as `T`. The type is not checked at runtime.
   */
  get<T = unknown>(url: string, config?: Record<string, unknown>): Promise<T>

  /**
   * Performs a POST request.
   *
   * @param url - Path of the endpoint, starting with `/api`.
   * @param data - Request body: an object is sent as JSON, a `FormData` as a file upload.
   * @param config - Extra request options, for example `onUploadProgress` or `responseType`.
   * @returns Body of the response as `T`. The type is not checked at runtime.
   */
  post<T = unknown>(url: string, data?: unknown, config?: Record<string, unknown>): Promise<T>

  /**
   * Performs a PUT request.
   *
   * @param url - Path of the endpoint, starting with `/api`.
   * @param data - Request body, sent as JSON.
   * @param config - Extra request options.
   * @returns Body of the response as `T`. The type is not checked at runtime.
   */
  put<T = unknown>(url: string, data?: unknown, config?: Record<string, unknown>): Promise<T>

  /**
   * Performs a PATCH request.
   *
   * @param url - Path of the endpoint, starting with `/api`.
   * @param data - Request body, sent as JSON. The backend changes only the fields that are present.
   * @param config - Extra request options.
   * @returns Body of the response as `T`. The type is not checked at runtime.
   */
  patch<T = unknown>(url: string, data?: unknown, config?: Record<string, unknown>): Promise<T>

  /**
   * Performs a DELETE request.
   *
   * @param url - Path of the endpoint, starting with `/api`.
   * @param config - Extra request options, for example `data` with the list of IDs to delete.
   * @returns Body of the response as `T`. The type is not checked at runtime.
   */
  delete<T = unknown>(url: string, config?: Record<string, unknown>): Promise<T>

  /**
   * Sends a POST form and lets the browser save the response as a file. The file goes to the disk while it is being
   * received, so its size does not matter for the memory. The end of the download is not reported.
   *
   * @param url - Path of the endpoint, starting with `/api`. It must answer with `Content-Disposition: attachment`.
   * @param fields - Form fields, every field can have several values.
   * @param onError - Called if the server answers with an error: with its message, or `null` if it cannot be read.
   */
  download(url: string, fields: Record<string, string[]>, onError: (message: string | null) => void): void
}
