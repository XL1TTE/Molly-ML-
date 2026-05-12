<script setup lang="ts">
import { ref, watch } from 'vue'
import { VueFlow, useVueFlow, MarkerType } from '@vue-flow/core'
import { Background } from '@vue-flow/background'
import { Controls } from '@vue-flow/controls'
import { FormalConcept } from '../types'

const props = defineProps<{
  concepts: FormalConcept[]
}>()

const nodes = ref<any[]>([])
const edges = ref<any[]>([])
const selectedNodeId = ref<string | null>(null)

const { onPaneReady, fitView, onNodeClick, onPaneClick } = useVueFlow()

onPaneReady(() => {
  fitView()
})

// Handle selection for highlighting
onNodeClick(({ node }) => {
  selectedNodeId.value = node.id
})

onPaneClick(() => {
  selectedNodeId.value = null
})

// Reactively update edge styles when selection changes
watch(selectedNodeId, (newId) => {
  edges.value = edges.value.map(edge => {
    const isHighlighted = newId && (edge.source === newId || edge.target === newId)
    return {
      ...edge,
      style: {
        ...edge.style,
        stroke: isHighlighted ? '#6366f1' : '#cbd5e1',
        strokeWidth: isHighlighted ? 3 : 1.5,
        opacity: isHighlighted ? 1 : 0.2,
        transition: 'all 0.2s ease'
      },
      animated: !!isHighlighted,
      markerEnd: {
        ...(typeof edge.markerEnd === 'object' ? edge.markerEnd : {}),
        color: isHighlighted ? '#6366f1' : '#cbd5e1',
        opacity: isHighlighted ? 1 : 0.2
      }
    }
  })
})

watch(() => props.concepts, (newConcepts) => {
  if (!newConcepts) return

  const newNodes: any[] = []
  const newEdges: any[] = []
  const conceptsMap = new Map(newConcepts.map(c => [c.id, c]))
  const levels: Record<number, FormalConcept[]> = {}
  
  newConcepts.forEach(c => {
    const level = c.intent.length
    if (!levels[level]) levels[level] = []
    levels[level].push(c)
  })

  // Standard FCA: Top (General) to Bottom (Specific)
  const sortedLevels = Object.keys(levels)
    .map(Number)
    .sort((a, b) => a - b)
  
  const levelToIndex = new Map(sortedLevels.map((lvl, idx) => [lvl, idx]))

  sortedLevels.forEach((levelValue) => {
    const concepts = levels[levelValue]
    const verticalIndex = levelToIndex.get(levelValue)!
    
    concepts.forEach((concept, index) => {
      newNodes.push({
        id: concept.id,
        type: 'default',
        data: { 
          intent: concept.intent,
          extent: concept.extent,
          id: concept.id
        },
        position: { x: (index - (concepts.length - 1) / 2) * 300, y: verticalIndex * 200 },
        style: { 
          width: '180px',
          background: 'transparent',
          border: 'none',
          padding: '0'
        },
        draggable: false,
        selectable: true,
      })

      if (concept.parents) {
        concept.parents.forEach(parentId => {
          if (conceptsMap.has(parentId)) {
            newEdges.push({
              id: `edge-${concept.id}-${parentId}`,
              source: concept.id,
              target: parentId,
              type: 'smoothstep',
              // Default state: Dimmed
              style: { stroke: '#cbd5e1', strokeWidth: 1.5, opacity: 0.2 },
              animated: false,
              markerEnd: {
                type: MarkerType.ArrowClosed,
                width: 15,
                height: 15,
                color: '#cbd5e1',
              },
            })
          }
        })
      }
    })
  })

  nodes.value = newNodes
  edges.value = newEdges
  selectedNodeId.value = null // Reset selection on new data
  
  setTimeout(() => fitView(), 50)
}, { immediate: true })
</script>

<template>
  <div class="h-[700px] w-full border rounded-3xl overflow-hidden bg-slate-50 relative shadow-inner">
    <VueFlow 
      v-model:nodes="nodes" 
      v-model:edges="edges"
      :fit-view-on-init="true"
      :nodes-connectable="false"
      :elements-selectable="true"
      :nodes-draggable="false"
      :pan-on-drag="true"
      :zoom-on-scroll="true"
      :delete-key="null"
      :selection-key="null"
      :multi-selection-key="null"
    >
      <template #node-default="{ data, selected }">
        <div class="fca-node group transition-all duration-300" :class="{ 'is-selected': selected }">
          <!-- Attributes (Top Section) -->
          <div 
            class="fca-intent bg-indigo-600 text-white rounded-t-xl py-1 px-2 text-[9px] font-bold truncate text-center border-x-2 border-t-2 border-indigo-700 group-hover:bg-indigo-500"
            :class="{ 'ring-4 ring-indigo-400/30': selected }"
            :title="data.intent.join(', ')"
          >
             {{ data.intent.length > 0 ? data.intent.join(', ') : '∅' }}
          </div>
          
          <!-- Concept Core (Circle) -->
          <div class="fca-core w-8 h-8 rounded-full bg-white border-4 border-indigo-600 mx-auto -my-1 z-10 relative flex items-center justify-center shadow-md group-hover:scale-110 transition-transform"
               :class="{ 'border-indigo-400 scale-110': selected }">
            <div class="w-1.5 h-1.5 rounded-full bg-indigo-600"></div>
          </div>
          
          <!-- Objects (Bottom Section) -->
          <div 
            class="fca-extent bg-slate-100 text-slate-600 rounded-b-xl py-1 px-2 text-[9px] font-bold border-x-2 border-b-2 border-slate-200 text-center truncate group-hover:bg-slate-50"
            :title="'Objects: ' + data.extent.join(', ')"
          >
            Objs: {{ data.extent.length }}
          </div>
        </div>
      </template>

      <Background pattern-color="#cbd5e1" :gap="24" variant="lines" />
      <Controls />
    </VueFlow>
    
    <!-- Legend Overlay -->
    <div class="absolute bottom-6 right-6 bg-white/80 backdrop-blur-md p-4 rounded-2xl border border-slate-200 shadow-sm text-[10px] space-y-2">
      <div class="flex items-center space-x-2">
        <div class="w-3 h-3 bg-indigo-600 rounded-t-sm"></div>
        <span class="font-bold text-slate-700 uppercase tracking-tighter">Attributes (Intent)</span>
      </div>
      <div class="flex items-center space-x-2">
        <div class="w-3 h-3 bg-slate-200 rounded-b-sm"></div>
        <span class="font-bold text-slate-700 uppercase tracking-tighter">Objects (Extent)</span>
      </div>
      <div class="pt-1 text-slate-400 font-medium">Click node to trace Hierarchy</div>
    </div>
  </div>
</template>

<style>
@import '@vue-flow/core/dist/style.css';
@import '@vue-flow/core/dist/theme-default.css';

.fca-node {
  display: flex;
  flex-direction: column;
  width: 100%;
}

.vue-flow__edge-path {
  transition: stroke 0.2s, stroke-width 0.2s, opacity 0.2s;
}

.vue-flow__edge.selected .vue-flow__edge-path {
  stroke: #6366f1 !important;
  stroke-width: 3;
}
</style>