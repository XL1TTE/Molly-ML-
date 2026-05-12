<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { parseCSV } from './utils/csv'
import { Dataset, DatasetPreset, TaskResult, TaskStatus } from './types'
import axios from 'axios'
import ResultViewer from './components/ResultViewer.vue'

const { t, locale } = useI18n()
const currentStep = ref(1)
const dataset = ref<Dataset | null>(null)
const selectedAlgorithm = ref<string | null>(null)
const testSize = ref(0.2)
const result = ref<any>(null)
const loading = ref(false)
const presets = ref<DatasetPreset[]>([])
const presetError = ref<string | null>(null)
const currentTask = ref<TaskResult | null>(null)
const taskError = ref<string | null>(null)
const isDragging = ref(false)
let pollInterval: any = null

const toggleLanguage = () => {
  locale.value = locale.value === 'en' ? 'ru' : 'en'
}

const API_BASE = `${import.meta.env.VITE_API_BASE}/api`

const fetchPresets = async () => {
  presetError.value = null
  try {
    const response = await axios.get(`${API_BASE}/datasets/presets`)
    presets.value = response.data
  } catch (error) {
    console.error('Failed to fetch presets', error)
    presetError.value = "Failed to load presets. Make sure the backend is running."
  }
}

onMounted(() => {
  fetchPresets()
})

onUnmounted(() => {
  if (pollInterval) clearInterval(pollInterval)
})

const processFile = (file: File) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    const content = e.target?.result as string
    dataset.value = parseCSV(content)
    currentStep.value = 2
  }
  reader.readAsText(file)
}

const handleFileUpload = (event: Event) => {
  const file = (event.target as HTMLInputElement).files?.[0]
  if (file) processFile(file)
}

const onDrop = (event: DragEvent) => {
  isDragging.value = false
  const file = event.dataTransfer?.files?.[0]
  if (file && file.name.endsWith('.csv')) {
    processFile(file)
  } else if (file) {
    alert("Please drop a valid CSV file.")
  }
}

const selectPreset = async (id: string) => {
  loading.value = true
  try {
    const response = await axios.get(`${API_BASE}/datasets/presets/${id}`)
    dataset.value = response.data
    currentStep.value = 2
  } catch (error) {
    console.error('Failed to fetch preset data', error)
    alert("Error loading dataset. Please try again.")
  } finally {
    loading.value = false
  }
}

const runAlgorithm = async (algo: string) => {
  selectedAlgorithm.value = algo
  loading.value = true
  taskError.value = null
  result.value = null
  currentTask.value = null
  
  // Transition to result page immediately
  currentStep.value = 3

  try {
    const response = await axios.post(`${API_BASE}/algorithms/${algo}/train`, {
      dataset: dataset.value,
      params: {},
      test_size: testSize.value
    })
    
    currentTask.value = response.data
    
    if (currentTask.value?.status === TaskStatus.COMPLETED) {
      result.value = currentTask.value.result
      loading.value = false
    } else {
      startPolling(currentTask.value!.task_id)
    }
  } catch (error: any) {
    console.error(error)
    loading.value = false
    taskError.value = error.response?.data?.detail || "Algorithm execution failed to start."
  }
}

const startPolling = (taskId: string) => {
  if (pollInterval) clearInterval(pollInterval)
  
  pollInterval = setInterval(async () => {
    try {
      const response = await axios.get(`${API_BASE}/algorithms/tasks/${taskId}`)
      currentTask.value = response.data
      
      if (currentTask.value?.status === TaskStatus.COMPLETED) {
        result.value = currentTask.value.result
        loading.value = false
        clearInterval(pollInterval)
      } else if (currentTask.value?.status === TaskStatus.FAILED) {
        taskError.value = currentTask.value.error || "Algorithm execution failed."
        loading.value = false
        clearInterval(pollInterval)
      }
    } catch (error) {
      console.error('Polling error', error)
      clearInterval(pollInterval)
      loading.value = false
      taskError.value = "Lost connection to the server while processing."
    }
  }, 1000)
}

const algorithms = computed(() => [
  { id: 'kora', name: t('algorithms.kora.name'), description: t('algorithms.kora.description') },
  { id: 'test', name: t('algorithms.test.name'), description: t('algorithms.test.description') },
  { id: 'lad', name: t('algorithms.lad.name'), description: t('algorithms.lad.description') },
  { id: 'covering', name: t('algorithms.covering.name'), description: t('algorithms.covering.description') },
  { id: 'id3', name: t('algorithms.id3.name'), description: t('algorithms.id3.description') },
  { id: 'fca', name: t('algorithms.fca.name'), description: t('algorithms.fca.description') }
])
</script>

<template>
  <div class="min-h-screen bg-gray-50 flex flex-col text-gray-900">
    <header class="bg-white border-b px-6 py-4 flex justify-between items-center sticky top-0 z-10 shadow-sm">
      <div class="flex items-center space-x-3">
        <div class="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center text-white font-black text-xl">L</div>
        <h1 class="text-xl font-bold tracking-tight">{{ t('header.title') }}</h1>
      </div>
      <div class="flex items-center space-x-6">
        <button @click="toggleLanguage" class="flex items-center space-x-2 px-3 py-1.5 rounded-lg border border-gray-100 hover:border-blue-200 hover:bg-blue-50 transition-all group">
          <span class="text-xs font-black uppercase tracking-widest" :class="locale === 'en' ? 'text-blue-600' : 'text-gray-400'">EN</span>
          <div class="w-px h-3 bg-gray-200"></div>
          <span class="text-xs font-black uppercase tracking-widest" :class="locale === 'ru' ? 'text-blue-600' : 'text-gray-400'">RU</span>
        </button>
        <div class="flex items-center space-x-4">
          <div class="flex space-x-1">
            <div v-for="step in 3" :key="step" :class="['w-8 h-1.5 rounded-full transition-colors', currentStep >= step ? 'bg-blue-600' : 'bg-gray-200']"></div>
          </div>
          <span class="text-sm font-bold text-gray-500 uppercase tracking-widest">{{ t('header.step') }} {{ currentStep }}</span>
        </div>
      </div>
    </header>

    <main class="flex-1 max-w-7xl w-full mx-auto p-6 flex flex-col min-h-0">
      <div v-if="currentStep === 1" class="mt-8 animate-in fade-in slide-in-from-bottom-4 duration-700">
        <div class="max-w-2xl mx-auto text-center mb-12">
          <h2 class="text-5xl font-black text-gray-900 mb-4">{{ t('steps.data.title') }}</h2>
          <p class="text-gray-500 text-lg">{{ t('steps.data.subtitle') }}</p>
        </div>

        <div class="max-w-4xl mx-auto">
          <div 
            class="border-4 border-dashed rounded-3xl p-16 text-center bg-white transition-all group shadow-sm hover:shadow-xl relative overflow-hidden"
            :class="isDragging ? 'border-blue-500 bg-blue-50/50 scale-[1.01]' : 'border-gray-200 hover:border-blue-400'"
            @dragover.prevent="isDragging = true"
            @dragleave="isDragging = false"
            @drop.prevent="onDrop"
          >
            <div class="absolute inset-0 bg-blue-50 opacity-0 group-hover:opacity-10 transition-opacity"></div>
            <input type="file" @change="handleFileUpload" class="hidden" id="file-upload" accept=".csv" />
            <label for="file-upload" class="cursor-pointer block relative z-10">
              <div 
                class="transition-all transform mb-6"
                :class="isDragging ? 'text-blue-600 scale-110' : 'text-gray-400 group-hover:text-blue-500 group-hover:scale-110'"
              >
                <svg class="w-20 h-20 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                </svg>
              </div>
              <p 
                class="text-2xl font-bold transition-colors"
                :class="isDragging ? 'text-blue-700' : 'text-gray-700 group-hover:text-blue-600'"
              >
                {{ isDragging ? t('steps.data.dropzone') : t('steps.data.dropzone') }}
              </p>
              <p class="text-gray-400 mt-2">{{ t('steps.data.browse') }}</p>
            </label>
          </div>

          <div class="mt-20">
            <div class="flex items-center justify-between mb-8">
              <h3 class="text-2xl font-black flex items-center text-gray-800">
                <span class="bg-blue-600 w-3 h-10 rounded-lg mr-4"></span>
                {{ t('steps.data.templateTitle') }}
              </h3>
              <button v-if="presetError" @click="fetchPresets" class="text-blue-600 text-sm font-bold hover:underline">{{ t('common.retry') }}</button>
            </div>

            <div v-if="presets.length === 0 && !presetError" class="flex justify-center py-12">
              <div class="animate-pulse flex space-x-4">
                <div class="rounded-2xl bg-gray-200 h-40 w-64"></div>
                <div class="rounded-2xl bg-gray-200 h-40 w-64"></div>
                <div class="rounded-2xl bg-gray-200 h-40 w-64"></div>
              </div>
            </div>

            <div v-if="presetError" class="bg-red-50 text-red-700 p-6 rounded-2xl border border-red-100 flex items-center justify-between">
              <p class="font-medium">{{ presetError }}</p>
              <button @click="fetchPresets" class="bg-white px-4 py-2 rounded-lg shadow-sm border text-red-600 font-bold hover:bg-red-50 transition-colors">{{ t('common.retry') }}</button>
            </div>
            
            <div v-else class="grid grid-cols-1 md:grid-cols-3 gap-8">
              <div v-for="preset in presets" :key="preset.id" 
                @click="selectPreset(preset.id)"
                class="bg-white p-8 rounded-3xl border border-gray-100 shadow-sm hover:shadow-2xl hover:-translate-y-2 transition-all cursor-pointer group flex flex-col h-full ring-1 ring-black/[0.05]">
                <div class="flex-1">
                  <div class="w-12 h-12 bg-blue-50 text-blue-600 rounded-xl flex items-center justify-center font-black text-xl mb-6 group-hover:bg-blue-600 group-hover:text-white transition-all">
                    {{ preset.name[0] }}
                  </div>
                  <h4 class="font-black text-xl mb-3 group-hover:text-blue-600 transition-colors">{{ preset.name }}</h4>
                  <p class="text-gray-500 text-sm leading-relaxed">{{ preset.description }}</p>
                </div>
                <div class="mt-8 flex items-center justify-between">
                  <span class="text-blue-600 text-sm font-black uppercase tracking-wider opacity-0 group-hover:opacity-100 transition-all translate-x-[-10px] group-hover:translate-x-0">{{ t('steps.data.loadBtn') }}</span>
                  <div class="text-gray-300 group-hover:text-blue-600 transition-colors">
                    <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 8l4 4m0 0l-4 4m4-4H3"/></svg>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-if="currentStep === 2" class="animate-in fade-in slide-in-from-right-4 duration-500">
        <div class="flex items-center justify-between mb-12">
          <div>
            <h2 class="text-4xl font-black text-gray-900">{{ t('steps.algorithm.title') }}</h2>
            <p class="text-gray-500 text-lg">{{ t('steps.algorithm.subtitle') }}</p>
          </div>
          <button @click="currentStep = 1" class="group flex items-center bg-white px-6 py-3 rounded-2xl border font-bold text-gray-600 hover:text-blue-600 hover:border-blue-200 transition-all shadow-sm">
            <svg class="w-5 h-5 mr-2 transform group-hover:-translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"/></svg>
            {{ t('steps.algorithm.backBtn') }}
          </button>
        </div>

        <!-- Train/Test Split Selector -->
        <div class="mb-12 bg-white p-8 rounded-[2rem] border border-gray-100 shadow-sm flex flex-col md:flex-row items-center gap-10 ring-1 ring-black/[0.05]">
          <div class="flex-1 w-full">
            <div class="flex justify-between items-end mb-6">
              <div>
                <h3 class="text-xl font-black text-gray-800 uppercase tracking-tight">{{ t('steps.algorithm.splitTitle') }}</h3>
                <p class="text-gray-400 text-sm font-bold">{{ t('steps.algorithm.splitSubtitle') }}</p>
              </div>
              <div class="text-right">
                <span class="text-3xl font-black text-blue-600">{{ Math.round(testSize * 100) }}%</span>
                <span class="text-gray-400 font-bold text-sm ml-2">{{ t('steps.algorithm.testData') }}</span>
              </div>
            </div>
            <input 
              type="range" 
              v-model.number="testSize" 
              min="0" 
              max="0.8" 
              step="0.05" 
              class="w-full h-3 bg-gray-100 rounded-lg appearance-none cursor-pointer accent-blue-600 hover:accent-blue-700 transition-all"
            />
            <div class="flex justify-between mt-4">
              <span class="text-[10px] font-black text-gray-400 uppercase tracking-widest">{{ t('steps.algorithm.splitTrain') }} ({{ Math.round((1-testSize)*100) }}%)</span>
              <span class="text-[10px] font-black text-gray-400 uppercase tracking-widest">{{ t('steps.algorithm.splitTest') }} ({{ Math.round(testSize*100) }}%)</span>
            </div>
          </div>
          <div class="hidden md:block w-px h-16 bg-gray-100"></div>
          <div class="flex items-center space-x-4">
            <div class="p-3 bg-blue-50 rounded-2xl">
              <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"/></svg>
            </div>
            <div>
              <p class="text-xs font-black text-gray-400 uppercase tracking-widest">{{ t('steps.algorithm.splitInfoTitle') }}</p>
              <p class="text-sm font-bold text-gray-700 leading-tight">{{ t('steps.algorithm.splitInfoText') }}</p>
            </div>
          </div>
        </div>
        
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          <div v-for="algo in algorithms" :key="algo.id" 
            @click="runAlgorithm(algo.id)"
            class="bg-white p-10 rounded-3xl border border-gray-100 shadow-sm hover:shadow-2xl hover:-translate-y-2 transition-all cursor-pointer group relative overflow-hidden ring-1 ring-black/[0.05]">
            <div class="absolute top-0 right-0 w-32 h-32 bg-blue-600/5 -mr-12 -mt-12 rounded-full group-hover:bg-blue-600 transition-all duration-700"></div>
            <div class="relative z-10">
              <div class="w-16 h-16 bg-blue-50 text-blue-600 rounded-2xl shadow-sm flex items-center justify-center mb-8 group-hover:text-white group-hover:bg-blue-500 group-hover:scale-110 transition-all duration-500">
                <span class="font-black text-3xl">{{ algo.name[0] }}</span>
              </div>
              <h3 class="font-black text-2xl mb-4 group-hover:text-blue-600 transition-colors">{{ algo.name }}</h3>
              <p class="text-gray-500 leading-relaxed">{{ algo.description }}</p>
            </div>
          </div>
        </div>
      </div>

      <div v-if="currentStep === 3" class="h-full flex flex-col animate-in fade-in zoom-in-95 duration-500">
        <div class="flex items-center justify-between mb-10">
          <div>
            <div class="flex items-center space-x-3 mb-2">
              <span class="bg-blue-100 text-blue-700 px-3 py-1 rounded-lg text-xs font-black uppercase tracking-widest">{{ selectedAlgorithm }}</span>
              <span class="text-gray-300">•</span>
              <span class="text-gray-500 text-sm font-bold">{{ t('steps.result.status') }}</span>
            </div>
            <h2 class="text-4xl font-black text-gray-900">{{ t('steps.result.title') }}</h2>
          </div>
          <div class="flex space-x-4">
            <button @click="currentStep = 2" class="px-8 py-3 bg-white border border-gray-200 rounded-2xl font-bold text-gray-600 hover:bg-gray-50 hover:border-gray-300 transition-all shadow-sm">{{ t('steps.result.listBtn') }}</button>
            <button @click="currentStep = 1" class="px-8 py-3 bg-blue-600 text-white rounded-2xl font-black hover:bg-blue-700 transition-all shadow-lg hover:shadow-blue-200 hover:-translate-y-0.5 active:translate-y-0">{{ t('steps.result.newBtn') }}</button>
          </div>
        </div>

        <div v-if="loading" class="flex-1 flex flex-col items-center justify-center">
          <div class="w-20 h-20 border-8 border-gray-100 border-t-blue-600 rounded-full animate-spin mb-6"></div>
          <p class="text-gray-500 font-bold animate-pulse text-xl uppercase tracking-widest">
            {{ currentTask?.status === 'processing' ? t('steps.result.processing') : t('steps.result.initializing') }}
          </p>
          <p v-if="currentTask?.task_id" class="text-gray-300 text-xs mt-4 font-mono">Task ID: {{ currentTask.task_id }}</p>
        </div>

        <div v-else-if="taskError" class="flex-1 flex flex-col items-center justify-center text-center p-10">
          <div class="w-24 h-24 bg-red-50 text-red-500 rounded-3xl flex items-center justify-center mb-8 shadow-inner">
             <svg class="w-12 h-12" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/></svg>
          </div>
          <h3 class="text-3xl font-black text-gray-900 mb-4">{{ t('steps.result.failed') }}</h3>
          <p class="text-gray-500 text-lg max-w-md mb-10 leading-relaxed">{{ taskError }}</p>
          <button @click="currentStep = 2" class="bg-gray-900 text-white px-10 py-4 rounded-2xl font-black hover:bg-gray-800 transition-all shadow-xl hover:-translate-y-1">{{ t('steps.result.returnBtn') }}</button>
        </div>

        <div v-else class="flex-1 bg-white rounded-[2.5rem] border border-gray-100 p-10 overflow-hidden shadow-2xl ring-1 ring-black/[0.05] flex flex-col">
          <ResultViewer :result="result" :algorithmId="selectedAlgorithm || ''" :dataset="dataset" />
        </div>
      </div>
    </main>
  </div>
</template>

<style>
.animate-in {
  animation-duration: 0.5s;
  animation-fill-mode: both;
}

@keyframes fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slide-in-from-bottom-4 {
  from { transform: translateY(1rem); }
  to { transform: translateY(0); }
}

@keyframes slide-in-from-right-4 {
  from { transform: translateX(1rem); }
  to { transform: translateX(0); }
}

@keyframes zoom-in-95 {
  from { transform: scale(0.95); opacity: 0; }
  to { transform: scale(1); opacity: 1; }
}

.animate-in.fade-in { animation-name: fade-in; }
.animate-in.slide-in-from-bottom-4 { animation-name: fade-in, slide-in-from-bottom-4; }
.animate-in.slide-in-from-right-4 { animation-name: fade-in, slide-in-from-right-4; }
.animate-in.zoom-in-95 { animation-name: fade-in, zoom-in-95; }
</style>
