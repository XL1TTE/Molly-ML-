<script setup lang="ts">
import { computed } from 'vue'
import { VueFlow, useVueFlow } from '@vue-flow/core'
import { Background } from '@vue-flow/background'
import { Controls } from '@vue-flow/controls'
import { TreeNode } from '../types'

const props = defineProps<{
  root: TreeNode
}>()

const { onPaneReady, fitView } = useVueFlow()

onPaneReady(() => {
  fitView()
})

const elements = computed(() => {
  const nodes: any[] = []
  const edges: any[] = []
  
  // Track width at each depth to calculate global offsets
  const depthWidths: Record<number, number> = {}
  
  const calculateWidth = (node: TreeNode, depth: number): number => {
    if (node.is_leaf || !node.children || node.children.length === 0) {
      return 1
    }
    const width = node.children.reduce((acc, child) => acc + calculateWidth(child, depth + 1), 0)
    return width
  }

  const traverse = (node: TreeNode, parentId: string | null = null, depth = 0, leftBoundary = 0) => {
    const nodeWidth = calculateWidth(node, depth)
    const currentId = `node-${Math.random().toString(36).substr(2, 9)}`
    
    // Position node in the center of its allocated width
    const xPos = (leftBoundary + nodeWidth / 2) * 350
    const yPos = depth * 200

    const label = node.is_leaf 
      ? `Class: ${node.prediction}`
      : `Split: ${node.feature}`
    
    nodes.push({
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
      }
    })

    if (parentId) {
      edges.push({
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
      node.children.forEach((child) => {
        const childWidth = calculateWidth(child, depth + 1)
        traverse(child, currentId, depth + 1, currentLeft)
        currentLeft += childWidth
      })
    }
  }

  traverse(props.root)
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
      <Background pattern-color="#cbd5e1" :gap="20" />
      <Controls />
    </VueFlow>
  </div>
</template>

<style>
@import '@vue-flow/core/dist/style.css';
@import '@vue-flow/core/dist/theme-default.css';

.vue-flow__node {
  transition: all 0.2s ease-in-out;
}
.vue-flow__node:hover {
  transform: scale(1.05);
  z-index: 10;
}
</style>
