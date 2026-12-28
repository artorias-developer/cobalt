/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { onMounted, onUnmounted, ref, watch } from "vue"
import type { Ref } from "vue"

const DROPDOWN_MOBILE_BREAKPOINT = 768
const DROPDOWN_OFFSET_MOBILE = 10
const DROPDOWN_OFFSET_DESKTOP = 20
const DROPDOWN_GAP = 10

/**
 * What {@link useDropdown} has to know about its component.
 */
interface DropdownOptions {
  /** Element that opens the dropdown, the dropdown is placed next to it. */
  triggerRef: Ref<HTMLElement | null>
  /** The dropdown itself. It is drawn at the end of the page and not inside the trigger. */
  dropdownRef: Ref<HTMLElement | null>
  /** Finds one item inside the dropdown, its height is measured. */
  itemSelector: string
  /** Gets how many items must fit below the trigger; with less space the dropdown opens upward. */
  getMinimumItems: () => number
  /** Gets the horizontal position and the width by the place of the trigger. */
  getHorizontalStyle: (triggerRect: DOMRect) => Record<string, string>
}

/**
 * State and position of a dropdown that is drawn over the page. It closes after a click next to it and on Escape.
 *
 * @param options - See {@link DropdownOptions}.
 * @returns State, CSS of the dropdown and functions to open and close it.
 */
export function useDropdown(options: DropdownOptions) {
  const { triggerRef, dropdownRef, itemSelector, getMinimumItems, getHorizontalStyle } = options

  const isOpen = ref(false)
  const style = ref<Record<string, string>>({})

  /**
   * Opens the dropdown, or closes it if it is open.
   */
  function toggle(): void {
    isOpen.value = !isOpen.value
  }

  /**
   * Closes the dropdown.
   */
  function close(): void {
    isOpen.value = false
  }

  /**
   * Closes the dropdown after a click next to it.
   *
   * @param event - Click anywhere on the page.
   */
  function handleClickOutside(event: MouseEvent): void {
    const target = event.target as Node

    if (
      triggerRef.value &&
      !triggerRef.value.contains(target) &&
      !dropdownRef.value?.contains(target)
    ) {
      close()
    }
  }

  /**
   * Closes the open dropdown on Escape. It listens in the capture phase and stops the event, so it runs before
   * {@link Popup} and the popup around the dropdown stays open.
   *
   * @param event - Key press anywhere on the page.
   */
  function handleEscape(event: KeyboardEvent): void {
    if (event.key !== "Escape" || !isOpen.value) return

    event.stopPropagation()
    close()
  }

  /**
   * Computes the position when the dropdown opens.
   *
   * @param value - Whether the dropdown is opening or closing.
   */
  watch(isOpen, (value: boolean): void => {
    if (!value || !triggerRef.value || !dropdownRef.value) return

    const rect = triggerRef.value.getBoundingClientRect()
    const offset = window.innerWidth <= DROPDOWN_MOBILE_BREAKPOINT ? DROPDOWN_OFFSET_MOBILE : DROPDOWN_OFFSET_DESKTOP
    const itemHeight = dropdownRef.value.querySelector(itemSelector)?.getBoundingClientRect().height ?? 0
    const minItemsHeight = itemHeight * getMinimumItems()

    const spaceBelow = window.innerHeight - rect.bottom - DROPDOWN_GAP - offset
    const spaceAbove = rect.top - DROPDOWN_GAP - offset
    const openUp = spaceBelow < minItemsHeight && spaceAbove > spaceBelow

    style.value = {
      position: "fixed",
      zIndex: "1000",
      ...getHorizontalStyle(rect),
      ...(openUp
        ? {
          bottom: `${window.innerHeight - rect.top + DROPDOWN_GAP}px`,
          maxHeight: `${spaceAbove}px`
        }
        : {
          top: `${rect.bottom + DROPDOWN_GAP}px`,
          maxHeight: `${spaceBelow}px`
        }
      )
    }
  }, { flush: "post" })

  onMounted(() => {
    document.addEventListener("click", handleClickOutside)
    document.addEventListener("keydown", handleEscape, { capture: true })
  })

  onUnmounted(() => {
    document.removeEventListener("click", handleClickOutside)
    document.removeEventListener("keydown", handleEscape, { capture: true })
  })

  return { isOpen, style, toggle, close }
}
