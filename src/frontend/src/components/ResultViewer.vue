<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { List, Table, BarChart3, Grid3X3, BrainCircuit, Info, Sparkles, Target, Zap } from 'lucide-vue-next'
import Tabs from './Tabs.vue'
import TreeView from './TreeView.vue'
import HasseDiagram from './HasseDiagram.vue'
import ConfusionMatrix from './ConfusionMatrix.vue'
import DataTable from './DataTable.vue'
import { KoraModel, TestAlgorithmModel, LadModel, CoveringSetsModel, DecisionTreeModel, FcaModel, Dataset } from '../types'

const { t } = useI18n()
const props = defineProps<{
  result: any
  algorithmId: string
  dataset: Dataset | null
}>()

const activeTab = ref('list')

watch(() => props.algorithmId, (newId) => {
  if (newId === 'id3' || newId === 'fca') {
    activeTab.value = 'graphics'
  } else {
    activeTab.value = 'list'
  }
}, { immediate: true })

const tabs = computed(() => {
  const base = [
    { id: 'list', label: t('results.tabs.view'), icon: List },
    { id: 'table', label: t('results.tabs.data'), icon: Table },
  ]

  if (props.algorithmId === 'id3' || props.algorithmId === 'fca') {
    base[0] = { id: 'graphics', label: t('results.tabs.diagram'), icon: BrainCircuit }
  }

  if (props.result?.metrics) {
    base.push({ id: 'metrics', label: t('results.tabs.accuracy'), icon: Grid3X3 })
  }

  return base
})

const legend = computed(() => {
  const algoKeys = ['kora', 'test', 'lad', 'covering', 'id3', 'fca']
  if (algoKeys.includes(props.algorithmId)) {
    return {
      title: t(`results.legends.${props.algorithmId}.title`),
      description: t(`results.legends.${props.algorithmId}.description`),
      howToRead: t(`results.legends.${props.algorithmId}.howToRead`),
      tabs: {
        list: t(`results.legends.${props.algorithmId}.tabs.list`, '', { default: '' }),
        graphics: t(`results.legends.${props.algorithmId}.tabs.graphics`, '', { default: '' }),
        table: t(`results.legends.${props.algorithmId}.tabs.table`, '', { default: '' }),
        metrics: t(`results.legends.${props.algorithmId}.tabs.metrics`, '', { default: '' })
      }
    }
  }
  return { title: t('steps.result.status'), description: "", howToRead: "", tabs: {} }
})

const kora = computed(() => props.result as KoraModel)
const test = computed(() => props.result as TestAlgorithmModel)
const lad = computed(() => props.result as LadModel)
const covering = computed(() => props.result as CoveringSetsModel)
const id3 = computed(() => props.result as DecisionTreeModel)
const fca = computed(() => props.result as FcaModel)
</script>

<template>
  <div class="h-full flex flex-col space-y-8">
    <!-- Algorithm Legend Header -->
    <div class="bg-gradient-to-br from-blue-600 to-blue-800 rounded-3xl p-8 text-white shadow-xl shadow-blue-100 relative overflow-hidden">
      <Sparkles class="absolute top-[-20px] right-[-20px] w-40 h-40 text-white/10 rotate-12" />
      <div class="relative z-10">
        <div class="flex items-center space-x-3 mb-4">
          <div class="p-2 bg-white/20 backdrop-blur-md rounded-xl">
            <Info class="w-5 h-5 text-white" />
          </div>
          <h3 class="text-2xl font-black">{{ legend.title }}</h3>
        </div>
        <p class="text-blue-100 font-medium max-w-3xl leading-relaxed">
          {{ legend.description }}
        </p>
        <div class="mt-6 flex flex-wrap gap-4">
          <div class="flex items-center bg-black/10 backdrop-blur-sm px-4 py-2 rounded-xl border border-white/10">
            <Target class="w-4 h-4 mr-2 text-blue-300" />
            <span class="text-xs font-bold uppercase tracking-wider">{{ t('results.goal') }}: {{ legend.tabs[activeTab] || t('steps.result.status') }}</span>
          </div>
          <div class="flex items-center bg-black/10 backdrop-blur-sm px-4 py-2 rounded-xl border border-white/10">
            <Zap class="w-4 h-4 mr-2 text-yellow-400" />
            <span class="text-xs font-bold uppercase tracking-wider">{{ t('results.howToRead') }}: {{ legend.howToRead ? t('results.instructionBelow') : t('results.visualView') }}</span>
          </div>
        </div>
      </div>
    </div>

    <div class="flex-1 flex flex-col min-h-0">
      <Tabs :tabs="tabs" v-model:activeTab="activeTab">
        <template #default="{ activeTab }">
          <div class="h-full flex flex-col">
            
            <!-- Context Hint for Active Tab -->
            <div v-if="legend.howToRead && (activeTab === 'list' || activeTab === 'graphics')" class="mb-6 p-5 bg-orange-50 border border-orange-100 rounded-2xl flex items-start space-x-4 animate-in fade-in duration-500">
              <div class="p-2 bg-orange-100 rounded-lg text-orange-600">
                <BrainCircuit class="w-5 h-5" />
              </div>
              <div>
                <h4 class="text-orange-900 font-black text-sm uppercase tracking-tight mb-1">{{ t('results.interpretationGuide') }}</h4>
                <p class="text-orange-800/80 text-sm leading-relaxed font-medium">{{ legend.howToRead }}</p>
              </div>
            </div>

            <div v-if="activeTab === 'list' || activeTab === 'graphics'" class="flex-1 min-h-0">
              <!-- KORA -->
              <div v-if="algorithmId === 'kora'" class="space-y-6">
                <div v-for="(p, i) in kora.patterns" :key="i" class="p-6 border border-gray-100 rounded-2xl flex items-center justify-between hover:border-blue-200 hover:bg-blue-50/30 transition-all group">
                  <div>
                    <span class="text-[10px] font-black uppercase tracking-widest text-gray-400">Pattern #{{i+1}}</span>
                    <div class="flex flex-wrap gap-2 mt-2">
                      <span v-for="(idx, j) in p.feature_indices" :key="j" class="px-3 py-1.5 bg-white border border-gray-100 rounded-lg text-xs font-bold shadow-sm">
                        <span class="text-blue-600">{{ dataset?.features[idx] }}</span> = {{ p.values[j] }}
                      </span>
                    </div>
                  </div>
                  <div class="text-right">
                    <div class="text-2xl font-black text-blue-600">{{ p.target_class }}</div>
                    <div class="text-[10px] font-bold text-gray-400 uppercase tracking-tighter">Coverage: {{ p.coverage }}</div>
                  </div>
                </div>
              </div>

              <!-- TEST -->
              <div v-if="algorithmId === 'test'" class="max-w-3xl space-y-8">
                <div v-for="(weight, feature) in test.feature_weights" :key="feature" class="space-y-3">
                  <div class="flex justify-between items-end">
                    <span class="text-sm font-black text-gray-700">{{ feature }}</span>
                    <span class="text-xl font-black text-blue-600">{{ (weight * 100).toFixed(1) }}%</span>
                  </div>
                  <div class="w-full bg-gray-100 rounded-full h-3 overflow-hidden p-0.5">
                    <div class="bg-blue-600 h-full rounded-full transition-all duration-1000" :style="{ width: `${weight * 100}%` }"></div>
                  </div>
                </div>
              </div>

              <!-- LAD -->
              <div v-if="algorithmId === 'lad'" class="space-y-6">
                <div v-for="(p, i) in lad.patterns" :key="i" class="p-6 border border-gray-100 rounded-2xl flex items-center justify-between bg-white hover:border-green-200 hover:bg-green-50/20 transition-all">
                  <div>
                    <span class="text-[10px] font-black uppercase tracking-widest text-gray-400">Logic Rule</span>
                    <div class="flex flex-wrap gap-2 mt-2">
                      <span v-for="(val, feat) in p.conditions" :key="feat" class="px-3 py-1.5 bg-green-50 text-green-700 border border-green-100 rounded-lg text-xs font-bold">
                        {{ feat }} ≡ {{ val }}
                      </span>
                    </div>
                  </div>
                  <div class="text-right">
                    <div class="text-2xl font-black text-green-600">{{ p.target_class }}</div>
                    <div class="text-[10px] font-bold text-gray-400">Pure Coverage: {{ p.pos_coverage }}</div>
                  </div>
                </div>
              </div>

              <!-- Covering -->
              <div v-if="algorithmId === 'covering'" class="space-y-6">
                <div v-for="(rule, i) in covering.rules" :key="i" class="p-6 border border-gray-100 rounded-2xl flex items-center justify-between bg-white hover:border-purple-200 hover:bg-purple-50/20 transition-all">
                  <div>
                    <span class="text-[10px] font-black uppercase tracking-widest text-gray-400">Minimal Set</span>
                    <div class="flex flex-wrap gap-2 mt-2">
                      <span v-for="(val, feat) in rule.values" :key="feat" class="px-3 py-1.5 bg-purple-50 text-purple-700 border border-purple-100 rounded-lg text-xs font-bold">
                        {{ feat }} = {{ val }}
                      </span>
                    </div>
                  </div>
                  <div class="text-right">
                    <div class="text-2xl font-black text-purple-600">{{ rule.target_class }}</div>
                    <div class="text-[10px] font-bold text-gray-400">Coverage: {{ rule.coverage }}</div>
                  </div>
                </div>
              </div>

              <!-- ID3 -->
              <div v-if="algorithmId === 'id3'" class="h-full">
                <TreeView :root="id3.root" />
              </div>

              <!-- FCA -->
              <div v-if="algorithmId === 'fca'" class="h-full">
                <HasseDiagram :concepts="fca.concepts" />
              </div>
            </div>

            <div v-if="activeTab === 'table'" class="flex-1 min-h-0">
              <DataTable 
                v-if="dataset"
                :headers="dataset.features" 
                :data="dataset.data" 
                :target="dataset.target" 
              />
            </div>

            <div v-if="activeTab === 'metrics'" class="flex-1 flex flex-col items-center justify-center space-y-12 py-10">
              <div class="flex items-center space-x-10">
                <div class="text-center">
                  <div class="text-7xl font-black text-blue-600">{{ (result.metrics.accuracy * 100).toFixed(1) }}%</div>
                  <div class="text-sm font-black text-gray-400 uppercase tracking-widest mt-2">{{ t('results.overallAccuracy') }}</div>
                </div>
                <div class="h-20 w-px bg-gray-100"></div>
                <div class="space-y-2">
                  <div class="flex items-center space-x-3">
                    <div class="w-3 h-3 bg-green-500 rounded-full"></div>
                    <span class="text-xs font-bold text-gray-600">{{ t('results.precisionFocus') }}</span>
                  </div>
                  <div class="flex items-center space-x-3">
                    <div class="w-3 h-3 bg-blue-500 rounded-full"></div>
                    <span class="text-xs font-bold text-gray-600">{{ t('results.recallBalance') }}</span>
                  </div>
                </div>
              </div>
              
              <ConfusionMatrix 
                :labels="result.metrics.confusion_matrix.labels" 
                :matrix="result.metrics.confusion_matrix.matrix" 
              />
            </div>
          </div>
        </template>
      </Tabs>
    </div>
  </div>
</template>
