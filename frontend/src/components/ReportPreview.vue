<script setup lang="ts">
import P01Cover from './pages/P01Cover.vue'
import P02Overview from './pages/P02Overview.vue'
import P03Glucose from './pages/P03Glucose.vue'
import PagePlaceholder from './pages/PagePlaceholder.vue'
import type { ReportData } from '../types'

defineProps<{ data: ReportData; page: number }>()
</script>

<template>
  <div class="page-frame">
    <P01Cover v-if="page === 1" :data="data" />
    <P02Overview v-else-if="page === 2" :data="data" />
    <P03Glucose v-else-if="page === 3" :data="data" />
    <PagePlaceholder v-else :page="page" :data="data" />
  </div>
</template>

<style scoped>
.page-frame {
  width: var(--page-width);
  height: var(--page-height);
  background: #FFFFFF;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.12);
  position: relative;
  overflow: hidden;
  transform-origin: top center;
  transform: scale(0.55);
  margin-bottom: calc(var(--page-height) * -0.45);
}
</style>
