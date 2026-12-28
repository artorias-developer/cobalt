<!--
  - Copyright (C) 2026 Artorias
  - Author: Artorias
  - Repository: https://github.com/artorias-developer/cobalt
  - SPDX-License-Identifier: AGPL-3.0-or-later
  -->

<template>
  <div class="chart" ref="chartRef" :data-last-value="lastValue"/>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n"
import { ref, shallowRef, onUnmounted, inject, nextTick } from "vue"
import { use } from "echarts/core"
import { LineChart } from "echarts/charts"
import { GridComponent, TooltipComponent } from "echarts/components"
import { CanvasRenderer } from "echarts/renderers"
import { init, graphic } from "echarts/core"
import type { ECharts } from "echarts/core"
import type { EChartsOption, TooltipComponentFormatterCallbackParams } from "echarts"

import { DOCUMENT_HELPER_KEY } from "@/constants"
import type { Color, ChartPoint } from "@/types"

use([LineChart, GridComponent, TooltipComponent, CanvasRenderer])

const props = defineProps<{
  color: Color
  labelsToShow: number
  maxPoints: number
}>()

defineExpose({
  initChart,
  setData,
  addPoint,
  showLoading,
  hideLoading
})

const documentHelper = inject(DOCUMENT_HELPER_KEY)!
const { t } = useI18n()

const chartRef = ref<HTMLDivElement | null>(null)
const chart = shallowRef<ECharts | null>(null)
// The chart is a canvas, so the newest value is also put on the element, where the E2E tests can read it.
const lastValue = ref<number | undefined>(undefined)
const gradientCache = new Map<string, graphic.LinearGradient>()

let resizeObserver: ResizeObserver | null = null
let resizeTimeout: number | undefined

/**
 * Creates the filling under the line. Gradients are kept per color and height, because the chart needs
 * the same one again on every redraw.
 *
 * @param height - Height of the chart in pixels.
 * @returns Gradient from top to bottom.
 */
function buildGradient(height: number): graphic.LinearGradient {
  const key = `${props.color}-${height}`
  if (gradientCache.has(key)) return gradientCache.get(key)!

  const hexColor = documentHelper.getRootStyle(`--color-${props.color}-soft`)

  const gradient = new graphic.LinearGradient(0, 0, 0, 1, [
    {offset: 0, color: `${hexColor}40`},
    {offset: 1, color: `${hexColor}15`}
  ])

  gradientCache.set(key, gradient)
  return gradient
}

/**
 * Calculates how many labels of the time axis to skip, so that about `labelsToShow` of them are visible.
 *
 * @param dataLength - Number of points.
 * @returns Labels hidden between two visible ones, `0` shows all.
 */
function calculateInterval(dataLength: number): number {
  if (dataLength <= 1 || props.labelsToShow <= 1) return 0

  const step = (dataLength - 1) / (props.labelsToShow - 1)
  const interval = Math.ceil(step) - 1

  return Math.max(0, interval)
}

/**
 * Fills the beginning with zero points while there is little history, so the line always starts at the right
 * edge and moves to the left.
 *
 * @param data - Points from old to new.
 * @returns At least `maxPoints` points.
 */
function padData(data: Array<ChartPoint>): Array<ChartPoint> {
  const paddingNeeded = props.maxPoints - data.length
  if (paddingNeeded <= 0) return data

  const emptyPoints = Array.from({length: paddingNeeded}, () => ({
    date: "00:00",
    value: 0
  }))

  return [...emptyPoints, ...data]
}

/**
 * Builds the full look of the chart. The colors are read from the theme at this moment,
 * a canvas does not follow later changes of CSS.
 *
 * @param data - Points from old to new.
 * @returns Options for the first drawing, {@link setData} changes only the values.
 */
function createOption(data: Array<ChartPoint>): EChartsOption {
  const mainColor = documentHelper.getRootStyle(`--color-${props.color}-soft`)
  const titleColor = documentHelper.getRootStyle("--color-title")
  const textColor = documentHelper.getRootStyle("--color-description")
  const blockColor = documentHelper.getRootStyle("--color-block-alt")
  const borderColor = documentHelper.getRootStyle("--color-border-alt")
  const shadowEasy = documentHelper.getRootStyle("--shadow-soft")

  const paddedData = padData(data)
  const chartHeight = chartRef.value?.clientHeight || 220
  const isMobile = window.innerWidth <= 768

  return {
    animation: false,
    grid: {
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      containLabel: false
    },
    tooltip: {
      trigger: "axis",
      backgroundColor: blockColor,
      borderColor: borderColor,
      borderWidth: 1,
      padding: 10,
      extraCssText: `box-shadow: ${shadowEasy};`,
      axisPointer: {
        type: "line",
        lineStyle: {
          color: textColor
        }
      },
      textStyle: {
        color: textColor,
        fontFamily: "Montserrat",
        fontSize: 14,
        fontWeight: 600
      },
      formatter: (params: TooltipComponentFormatterCallbackParams) => {
        const param = Array.isArray(params) ? params[0] : params
        if (!param?.name) return ""
        return `<div style="color: ${titleColor}; font-size: 14px; font-weight: 600; margin-bottom: 4px;">${param.name}</div>${param.value}%`
      }
    },
    xAxis: {
      type: "category",
      boundaryGap: true,
      data: paddedData.map(d => d.date),
      axisLine: {
        show: false
      },
      axisTick: {
        show: false
      },
      axisLabel: {
        color: textColor,
        fontFamily: "Montserrat",
        fontSize: isMobile ? 14 : 16,
        fontWeight: 600,
        margin: 15,
        align: "center",
        showMinLabel: true,
        showMaxLabel: true,
        alignMinLabel: "left",
        alignMaxLabel: "right",
        interval: calculateInterval(paddedData.length)
      },
      splitLine: {
        show: false
      }
    },
    yAxis: {
      type: "value",
      min: 0,
      max: 100,
      interval: 25,
      axisLine: {
        show: false
      },
      axisTick: {
        show: false
      },
      axisLabel: {
        color: textColor,
        fontFamily: "Montserrat",
        fontSize: isMobile ? 14 : 16,
        fontWeight: 600,
        margin: 45,
        align: "left",
        formatter: (value: number) => {
          if (value === 0 || value === 50 || value === 100) {
            return value.toString()
          }
          return ""
        }
      },
      splitLine: {
        lineStyle: {
          color: borderColor
        }
      }
    },
    series: [
      {
        type: "line",
        smooth: 0.4,
        symbol: "circle",
        symbolSize: 0,
        showSymbol: false,
        lineStyle: {
          width: 2.5,
          color: mainColor
        },
        emphasis: {
          focus: "series",
          itemStyle: {
            color: mainColor,
            borderColor: blockColor,
            borderWidth: 2
          }
        },
        areaStyle: {
          color: buildGradient(chartHeight)
        },
        data: paddedData.map(d => d.value)
      }
    ]
  }
}

/**
 * Draws the chart. On an existing chart it only replaces the points. The chart follows the size of its
 * container until {@link cleanup}.
 *
 * @param data - Points from old to new.
 */
async function initChart(data: Array<ChartPoint>): Promise<void> {
  if (!chartRef.value) return

  if (chart.value) {
    setData(data)
    return
  }

  await nextTick()
  cleanup()

  // After `nextTick` above the container has its size, the chart takes it only once.
  chart.value = init(chartRef.value)

  resizeObserver = new ResizeObserver(() => {
    chart.value?.resize()
  })

  resizeObserver.observe(chartRef.value)
  chart.value.setOption(createOption(data))
}

/**
 * Replaces all points. Does nothing until {@link initChart} was called.
 *
 * @param data - Points from old to new.
 */
function setData(data: Array<ChartPoint>): void {
  if (!chart.value) return

  const paddedData = padData(data)
  lastValue.value = data.at(-1)?.value

  chart.value.setOption({
    xAxis: {
      data: paddedData.map(d => d.date),
      axisLabel: {
        interval: calculateInterval(paddedData.length)
      }
    },
    series: [{
      data: paddedData.map(d => d.value)
    }]
  })
}

/**
 * Adds a live value on the right. When there are more than `maxPoints`, the oldest point goes away.
 *
 * @param label - Time under the point.
 * @param value - Value in percent.
 */
function addPoint(label: string, value: number): void {
  if (!chart.value) return

  const option = chart.value.getOption()
  const xAxis = Array.isArray(option.xAxis) ? option.xAxis[0] : option.xAxis
  const series = Array.isArray(option.series) ? option.series[0] : option.series

  const labels = (xAxis?.data || []) as string[]
  const values = (series?.data || []) as number[]

  // ECharts returns its own arrays, so the new point is added without copying the whole history.
  labels.push(label)
  values.push(value)
  lastValue.value = value

  if (labels.length > props.maxPoints) {
    labels.shift()
    values.shift()
  }

  chart.value.setOption({
    xAxis: {
      data: labels,
      axisLabel: {
        interval: calculateInterval(labels.length)
      }
    },
    series: [{data: values}]
  })
}

/**
 * Covers the chart with a loading animation.
 */
function showLoading(): void {
  const mainColor = documentHelper.getRootStyle(`--color-${props.color}-soft`)
  const textColor = documentHelper.getRootStyle("--color-description")
  const blockColor = documentHelper.getRootStyle("--color-block")

  chart.value?.showLoading("default", {
    text: t("common.loading"),
    color: mainColor,
    textColor: textColor,
    maskColor: blockColor,
    showSpinner: true,
    spinnerRadius: 10,
    lineWidth: 3,
    fontSize: 14,
    fontWeight: 600,
    fontFamily: "Montserrat",
    zlevel: 0
  })
}

/**
 * Removes the animation of {@link showLoading}.
 */
function hideLoading(): void {
  chart.value?.hideLoading()
}

/**
 * Removes the chart with its timer and size observer. Without it every visit of the page would leave
 * a chart in memory.
 */
function cleanup(): void {
  if (resizeTimeout) {
    clearTimeout(resizeTimeout)
    resizeTimeout = undefined
  }

  if (resizeObserver) {
    resizeObserver.disconnect()
    resizeObserver = null
  }

  chart.value?.dispose()
  chart.value = null
}

onUnmounted(() => {
  cleanup()
  gradientCache.clear()
})
</script>