<script setup lang="ts">
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { ChevronLeft, ChevronRight, Search } from 'lucide-vue-next'

const { t } = useI18n()
const props = defineProps<{
  headers: string[]
  data: Record<string, any>[]
  target: string
}>()

const filterQuery = ref('')
const currentPage = ref(1)
const pageSize = 15

const filteredData = computed(() => {
  if (!filterQuery.value) return props.data
  const query = filterQuery.value.toLowerCase()
  return props.data.filter(row => 
    Object.values(row).some(val => String(val).toLowerCase().includes(query))
  )
})

const totalPages = computed(() => Math.ceil(filteredData.value.length / pageSize))
const paginatedData = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  return filteredData.value.slice(start, start + pageSize)
})

const goToPage = (page: number) => {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
  }
}
</script>

<template>
  <div class="flex flex-col h-full space-y-4">
    <div class="relative">
      <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-gray-400">
        <Search class="w-4 h-4" />
      </div>
      <input 
        v-model="filterQuery"
        type="text" 
        placeholder="Filter data..." 
        class="w-full pl-10 pr-4 py-3 bg-gray-50 border border-gray-100 rounded-2xl text-sm focus:ring-2 focus:ring-blue-500 focus:bg-white transition-all outline-none"
        @input="currentPage = 1"
      />
    </div>

    <div class="flex-1 overflow-auto border border-gray-100 rounded-2xl bg-white shadow-sm">
      <table class="w-full text-left text-sm">
        <thead class="bg-gray-50 border-b border-gray-100 sticky top-0 z-10">
          <tr>
            <th v-for="h in headers" :key="h" class="px-6 py-4 font-black text-gray-600 uppercase tracking-tighter">{{ h }}</th>
            <th class="px-6 py-4 font-black text-blue-600 uppercase tracking-tighter">{{ target }}</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-50">
          <tr v-for="(row, i) in paginatedData" :key="i" class="hover:bg-blue-50/30 transition-colors">
            <td v-for="h in headers" :key="h" class="px-6 py-4 text-gray-500 font-medium">{{ row[h] }}</td>
            <td class="px-6 py-4 font-bold text-blue-600">{{ row[target] }}</td>
          </tr>
          <tr v-if="paginatedData.length === 0">
            <td :colspan="headers.length + 1" class="px-6 py-20 text-center text-gray-400 font-bold uppercase tracking-widest italic">
              No matching records found
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="flex items-center justify-between px-2">
      <p class="text-xs font-bold text-gray-400 uppercase tracking-widest">
        {{ t('results.table.showing', { 
          start: (currentPage - 1) * pageSize + 1, 
          end: Math.min(currentPage * pageSize, filteredData.length), 
          total: filteredData.length 
        }) }}
      </p>
      
      <div class="flex items-center space-x-2">
        <button 
          @click="goToPage(currentPage - 1)"
          :disabled="currentPage === 1"
          class="p-2 rounded-xl border border-gray-100 hover:bg-gray-50 disabled:opacity-30 disabled:cursor-not-allowed transition-all"
        >
          <ChevronLeft class="w-5 h-5" />
        </button>
        
        <div class="flex items-center space-x-1">
          <button 
            v-for="p in totalPages" 
            :key="p"
            v-show="Math.abs(p - currentPage) < 3 || p === 1 || p === totalPages"
            @click="goToPage(p)"
            :class="[
              'w-10 h-10 rounded-xl text-xs font-black transition-all',
              currentPage === p ? 'bg-blue-600 text-white shadow-lg shadow-blue-200' : 'text-gray-400 hover:bg-gray-100'
            ]"
          >
            {{ p }}
          </button>
        </div>

        <button 
          @click="goToPage(currentPage + 1)"
          :disabled="currentPage === totalPages"
          class="p-2 rounded-xl border border-gray-100 hover:bg-gray-50 disabled:opacity-30 disabled:cursor-not-allowed transition-all"
        >
          <ChevronRight class="w-5 h-5" />
        </button>
      </div>
    </div>
  </div>
</template>
