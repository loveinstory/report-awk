<script setup lang="ts">
import type { ReportData } from '../../types'
defineProps<{ data: ReportData; page: string }>()
</script>

<template>
  <footer class="footer">
    <span class="company-name">{{ data.brand.companyFullName }}</span>
    <span class="page-num" :style="{ color: data.brand.primary }">{{ page }}</span>
  </footer>
</template>

<style scoped>
.footer {
  height: 48px;
  padding: 0 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  font-size: 12px;
  color: var(--color-text-gray);
  flex-shrink: 0;
}

.page-num {
  position: absolute;
  right: 56px;
  font-weight: bold;
}
</style>
