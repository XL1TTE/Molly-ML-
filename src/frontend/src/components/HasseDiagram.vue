<script setup lang="ts">
import { computed } from 'vue'
import { VueFlow, useVueFlow } from '@vue-flow/core'
import { Background } from '@vue-flow/background'
import { Controls } from '@vue-flow/controls'
import { FormalConcept } from '../types'

const props = defineProps<{
  concepts: FormalConcept[]
}>()

const { onPaneReady, fitView } = useVueFlow()

onPaneReady(() => {
  fitView()
})

const elements = computed(() => {
  const nodes: any[] = []
  const edges: any[] = []

  // Keep all concepts but improve the display logic
  const conceptsToRender = props.concepts

  const levels: Record<number, string[]> = {}
  conceptsToRender.forEach(c => {
    const level = c.intent.length
    if (!levels[level]) levels[level] = []
    levels[level].push(c.id)
  })

  Object.entries(levels).forEach(([level, ids]) => {
    const l = parseInt(level)
    ids.forEach((id, index) => {
      const concept = conceptsToRender.find(c => c.id === id)!
      nodes.push({
        id: concept.id,
        label: `Attributes: {${concept.intent.join(', ')}}\nObjects: ${concept.extent.length}`,
        position: { x: (index - (ids.length - 1) / 2) * 350, y: (l - 1) * 220 },
        style: { 
          padding: '12px', 
          borderRadius: '16px', 
          border: '2px solid #6366f1', 
          width: '240px', 
          fontSize: '11px', 
          textAlign: 'center', 
          backgroundColor: '#f5f3ff',
          color: '#312e81',
          fontWeight: '600',
          boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)'
        }
      })

      if (concept.parents) {
        concept.parents.forEach(parentId => {
          // Only add edge if both nodes exist in our rendered set
          if (conceptsToRender.find(c => c.id === parentId)) {
            edges.push({
              id: `edge-${concept.id}-${parentId}`,
              source: concept.id,
              target: parentId,
              type: 'smoothstep',
              style: { stroke: '#818cf8', strokeWidth: 3 },
              animated: true
            })
          }
        })
      }
    })
  })

  return [...nodes, ...edges]
})
</script>

<template>
  <div class="h-[600px] w-full border rounded-3xl overflow-hidden bg-white relative">
    <VueFlow 
      :nodes="elements.filter(e => !e.source)" 
      :edges="elements.filter(e => e.source)"
      :fit-view-on-init="true"
    >
      <Background pattern-color="#cbd5e1" :gap="24" />
      <Controls />
    </VueFlow>
  </div>
</template>

<style>
@import '@vue-flow/core/dist/style.css';
@import '@vue-flow/core/dist/theme-default.css';

.vue-flow__node {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.vue-flow__node:hover {
  border-color: #4f46e5 !important;
  background-color: #fff !important;
  transform: translateY(-5px);
}
</style>
