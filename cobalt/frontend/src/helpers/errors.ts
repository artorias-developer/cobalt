/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { isAxiosError } from "axios"

/**
 * Gets the HTTP status of a failed request.
 *
 * @param error - Anything caught in a `catch` block.
 * @returns The response status, or `undefined` if the error did not come from a server response
 * (no connection, an error in the code).
 */
export function getErrorStatus(error: unknown): number | undefined {
  return isAxiosError(error) ? error.response?.status : undefined
}

/**
 * Gets the text to show to the user for a failed request.
 * The backend answers every error with an already translated `message`.
 *
 * @param error - Anything caught in a `catch` block.
 * @param fallback - Translated text used when the response has no `message`: the server is not
 * reachable, or the answer came from nginx and not from the backend.
 * @returns The message of the backend or `fallback`.
 */
export function getErrorMessage(error: unknown, fallback: string): string {
  return isAxiosError<{ message?: string }>(error) ? error.response?.data?.message ?? fallback : fallback
}
