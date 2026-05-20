<script setup lang="ts">
import type { ReportData } from '../../types'
defineProps<{ data: ReportData; page: number }>()
</script>

<template>
  <div class="placeholder">
    <h2>P{{ String(page).padStart(2, '0') }}</h2>
    <p>该页骨架开发中</p>
    <p class="meta">设计稿可参考原 PNG 资源</p>
  </div>
</template>

<style scoped>
.placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #F0F6FA 0%, #EEF5EA 100%);
  color: var(--color-primary);
  font-family: var(--font-zh);
}

.placeholder h2 {
  font-size: 120px;
  font-weight: bold;
}

.placeholder p {
  font-size: 24px;
  margin-top: 12px;
}

.placeholder .meta {
  font-size: 16px;
  color: var(--color-text-gray);
  margin-top: 4px;
}
</style>
