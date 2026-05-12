<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()
const props = defineProps<{
  labels: string[]
  matrix: number[][]
}>()

const maxVal = computed(() => {
  let max = 0
  props.matrix.forEach(row => {
    row.forEach(val => {
      if (val > max) max = val
    })
  })
  return max || 1
})

const getOpacity = (val: number) => {
  return (val / maxVal.value) * 0.9 + 0.1
}

// Fixed widths for balancing
const ACTUAL_WIDTH = 40 // px
const ROW_LABEL_WIDTH = 100 // px
const TOTAL_LEFT_WIDTH = ACTUAL_WIDTH + ROW_LABEL_WIDTH // 140px
</script>

<template>
  <div class="flex flex-col items-center select-none w-full">
    <div class="mb-12 text-center">
      <h4 class="text-xl font-black text-gray-800 uppercase tracking-tight">{{ t('results.accuracy.title') }}</h4>
      <p class="text-gray-500 text-sm font-medium">{{ t('results.accuracy.subtitle') }}</p>
    </div>

    <!-- Balanced 3-Column Assembly -->
    <div class="flex items-start">
      
      <!-- LEFT COLUMN: Labels (Width: 140px) -->
      <div class="flex shrink-0" :style="{ width: TOTAL_LEFT_WIDTH + 'px' }">
        <!-- ACTUAL Label (Vertical) -->
        <div class="flex flex-col justify-center items-center" :style="{ width: ACTUAL_WIDTH + 'px' }">
          <div class="h-10 mb-2"></div> <!-- top offset -->
          <div class="flex-1 flex items-center">
            <div class="font-black text-[10px] uppercase tracking-[0.25em] text-indigo-500 bg-indigo-50 px-1.5 py-8 rounded-full [writing-mode:vertical-lr] rotate-180 shadow-sm border border-indigo-100/50">
              {{ t('results.accuracy.actual') }}
            </div>
          </div>
        </div>

        <!-- ROW LABELS -->
        <div class="flex flex-col pr-4" :style="{ width: ROW_LABEL_WIDTH + 'px' }">
          <div class="h-10 mb-2"></div> <!-- top offset -->
          <div v-for="label in labels" :key="label" class="h-24 flex items-center justify-end">
            <span class="text-[10px] font-black text-gray-400 uppercase truncate text-right leading-tight" :title="label">
              {{ label }}
            </span>
          </div>
        </div>
      </div>

      <!-- CENTER COLUMN: The Grid Area -->
      <div class="flex flex-col items-center">
        <!-- PREDICTED Header -->
        <div class="mb-3 font-black text-[10px] uppercase tracking-[0.25em] text-blue-600 bg-blue-50 px-8 py-2 rounded-full shadow-sm border border-blue-100/50 whitespace-nowrap">
          {{ t('results.accuracy.predicted') }}
        </div>

        <!-- Column Labels -->
        <div class="flex mb-2">
          <div v-for="label in labels" :key="label" class="w-24 text-center text-[10px] font-black text-gray-400 uppercase truncate px-1" :title="label">
            {{ label }}
          </div>
        </div>

        <!-- THE GRID -->
        <div class="flex flex-col space-y-2">
          <div v-for="(row, i) in matrix" :key="i" class="flex space-x-2">
            <div 
              v-for="(val, j) in row" 
              :key="j"
              class="w-24 h-24 rounded-3xl flex flex-col items-center justify-center transition-all duration-300 hover:scale-110 hover:z-10 shadow-sm border-2 border-white relative group cursor-help"
              :class="i === j ? 'text-white' : 'text-gray-900 bg-gray-50'"
              :style="{ 
                backgroundColor: i === j 
                  ? `rgba(37, 99, 235, ${getOpacity(val)})` 
                  : `rgba(243, 244, 246, 1)` 
              }"
            >
              <span class="text-3xl font-black">{{ val }}</span>
              <div v-if="i === j" class="absolute bottom-3 text-[8px] font-black uppercase tracking-widest opacity-40 group-hover:opacity-100 transition-opacity">{{ t('results.accuracy.match') }}</div>
              
              <!-- Custom Tooltip -->
              <div class="absolute -top-14 bg-gray-900 text-white px-4 py-2 rounded-xl text-[10px] font-bold opacity-0 group-hover:opacity-100 transition-all pointer-events-none whitespace-nowrap z-20 shadow-2xl scale-90 group-hover:scale-100">
                <div class="text-blue-300 mb-0.5">{{ t('results.accuracy.predicted') }}: {{ labels[j] }}</div>
                <div class="text-gray-400">{{ t('results.accuracy.actual') }}: {{ labels[i] }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- RIGHT COLUMN: Balance Spacer (Width: 140px) -->
      <div class="shrink-0" :style="{ width: TOTAL_LEFT_WIDTH + 'px' }"></div>

    </div>
    
    <!-- Legend -->
    <div class="mt-20 flex space-x-12 p-6 bg-white rounded-3xl border border-gray-100 shadow-sm">
      <div class="flex items-center">
        <div class="w-5 h-5 bg-blue-600 rounded-lg shadow-lg shadow-blue-100 mr-3"></div>
        <div class="flex flex-col">
          <span class="text-[10px] font-black uppercase tracking-widest text-gray-800">{{ t('results.accuracy.accurate') }}</span>
          <span class="text-[9px] font-bold text-gray-400 uppercase">{{ t('results.accuracy.classMatch') }}</span>
        </div>
      </div>
      <div class="flex items-center">
        <div class="w-5 h-5 bg-gray-100 border border-gray-200 rounded-lg mr-3"></div>
        <div class="flex flex-col">
          <span class="text-[10px] font-black uppercase tracking-widest text-gray-800">{{ t('results.accuracy.mismatch') }}</span>
          <span class="text-[9px] font-bold text-gray-400 uppercase">{{ t('results.accuracy.errorDensity') }}</span>
        </div>
      </div>
    </div>
  </div>
</template>
