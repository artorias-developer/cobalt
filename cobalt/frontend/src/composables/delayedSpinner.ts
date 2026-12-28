/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { onBeforeUnmount, ref, watch } from "vue"
import type { Ref } from "vue"

const SPINNER_DELAY_MS = 150

/**
 * Decides when a loading button shows its spinner. It appears only after a short delay ({@link SPINNER_DELAY_MS}),
 * so fast requests do not make the button blink.
 *
 * @param isLoading - Reads whether the button is loading, usually from a prop.
 * @returns `true` while the spinner is shown.
 */
export function useDelayedSpinner(isLoading: () => boolean | undefined): Ref<boolean> {
  const showSpinner = ref(false)

  let spinnerTimer: ReturnType<typeof setTimeout> | null = null

  /**
   * Cancels the planned spinner.
   */
  function clearSpinnerTimer(): void {
    if (spinnerTimer !== null) {
      clearTimeout(spinnerTimer)
      spinnerTimer = null
    }
  }

  watch(
    isLoading,
    (loading) => {
      clearSpinnerTimer()

      if (!loading) {
        showSpinner.value = false

        return
      }

      spinnerTimer = setTimeout(() => {
        showSpinner.value = true
        spinnerTimer = null
      }, SPINNER_DELAY_MS)
    },
    { immediate: true }
  )

  onBeforeUnmount(clearSpinnerTimer)

  return showSpinner
}
