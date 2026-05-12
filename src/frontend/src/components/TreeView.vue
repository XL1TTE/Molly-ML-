<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { VueFlow, useVueFlow } from '@vue-flow/core'
import { Background } from '@vue-flow/background'
import { Controls } from '@vue-flow/controls'
import { TreeNode } from '../types'

const props = defineProps<{
  root: TreeNode
}>()

const nodes = ref<any[]>([])
const edges = ref<any[]>([])
const { onPaneReady, fitView } = useVueFlow()

onPaneReady(() => {
  fitView()
})

watch(() => props.root, (newRoot) => {
  if (!newRoot) return

  const newNodes: any[] = []
  const newEdges: any[] = []
  
  const calculateWidth = (node: TreeNode): number => {
    if (node.is_leaf || !node.children || node.children.length === 0) {
      return 1
    }
    return node.children.reduce((acc, child) => acc + calculateWidth(child), 0)
  }

  const traverse = (node: TreeNode, parentId: string | null = null, depth = 0, leftBoundary = 0, path = '0') => {
    const nodeWidth = calculateWidth(node)
    const currentId = `node-${path}`
    
    // Position node in the center of its allocated width
    const xPos = (leftBoundary + nodeWidth / 2) * 350
    const yPos = depth * 200

    const label = node.is_leaf 
      ? `Class: ${node.prediction}`
      : `Split: ${node.feature}`
    
    newNodes.push({
      id: currentId,
      label,
      position: { x: xPos, y: yPos },
      class: node.is_leaf ? 'bg-green-100 border-green-500 text-green-900 font-bold' : 'bg-blue-50 border-blue-500 text-blue-900 font-bold',
      style: { 
        padding: '12px', 
        borderRadius: '12px', 
        border: '2px solid', 
        width: '200px', 
        textAlign: 'center',
        boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)'
      },
      draggable: false,
      selectable: true
    })

    if (parentId) {
      newEdges.push({
        id: `edge-${parentId}-${currentId}`,
        source: parentId,
        target: currentId,
        label: `if ${node.value}`,
        labelStyle: { fill: '#3b82f6', fontWeight: 800, fontSize: '10px' },
        style: { stroke: '#3b82f6', strokeWidth: 2 },
        animated: false
      })
    }

    if (node.children) {
      let currentLeft = leftBoundary
      node.children.forEach((child, index) => {
        const childWidth = calculateWidth(child)
        traverse(child, currentId, depth + 1, currentLeft, `${path}-${index}`)
        currentLeft += childWidth
      })
    }
  }

  traverse(newRoot)
  nodes.value = newNodes
  edges.value = newEdges
  
  setTimeout(() => fitView(), 50)
}, { immediate: true })
</script>

<template>
  <div class="h-[600px] w-full border rounded-3xl overflow-hidden bg-white relative">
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
      <Background pattern-color="#cbd5e1" :gap="20" />
      <Controls />
    </VueFlow>
  </div>
</template>

<style>
@import '@vue-flow/core/dist/style.css';
@import '@vue-flow/core/dist/theme-default.css';

.vue-flow__node {
  will-change: transform;
}
.vue-flow__node:hover {
  z-index: 10;
}
</style>
