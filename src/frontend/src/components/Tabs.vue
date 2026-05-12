<script setup lang="ts">
import { ref, computed } from 'vue'
import { List, Table, BarChart3, Grid3x3 } from 'lucide-vue-next'

const props = defineProps<{
  tabs: {
    id: string
    label: string
    icon: any
  }[]
}>()

const activeTab = ref(props.tabs[0]?.id)

const emit = defineEmits(['update:activeTab'])

const selectTab = (id: string) => {
  activeTab.value = id
  emit('update:activeTab', id)
}
</script>

<template>
  <div class="flex flex-col h-full">
    <div class="flex border-b border-gray-100 mb-8 space-x-1">
      <button 
        v-for="tab in tabs" 
        :key="tab.id"
        @click="selectTab(tab.id)"
        :class="[
          'flex items-center px-6 py-4 text-sm font-bold transition-all border-b-2 relative overflow-hidden',
          activeTab === tab.id 
            ? 'text-blue-600 border-blue-600 bg-blue-50/50' 
            : 'text-gray-400 border-transparent hover:text-gray-600 hover:bg-gray-50'
        ]"
      >
        <component :is="tab.icon" class="w-4 h-4 mr-2" />
        {{ tab.label }}
      </button>
    </div>
    
    <div class="flex-1 flex flex-col min-h-0">
      <slot :activeTab="activeTab"></slot>
    </div>
  </div>
</template>
