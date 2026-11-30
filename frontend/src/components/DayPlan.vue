<script setup>
import { computed, ref, watch } from 'vue'
import AttractionCard from './AttractionCard.vue'
import AttractionPicker from './AttractionPicker.vue'
import RouteInfo from './RouteInfo.vue'
import PosterPreview from './PosterPreview.vue'
import { queryRoute } from '../api/routes'

const props = defineProps({ day: { type: Object, required: true }, attractions: { type: Array, required: true } })
const emit = defineEmits(['add', 'remove', 'move'])
const route = ref(null); const routeError = ref(''); const loadingRoute = ref(false); const segmentModes = ref([])
const details = computed(() => props.day.attractions.map((item) => ({ ...item, attraction: props.attractions.find((value) => value.attraction_id === item.attraction_id) })).filter((item) => item.attraction))
const selectedIds = computed(() => props.day.attractions.map((item) => item.attraction_id))
const scheduleSummary = computed(() => {
  const visitMinutes = details.value.reduce((sum, item) => sum + (item.attraction.duration || 0), 0)
  const travelMinutes = (route.value?.segments || []).reduce((sum, seg) => sum + (seg.estimated_minutes || 0), 0)
  const totalDistance = (route.value?.segments || []).reduce((sum, seg) => sum + (seg.distance_meters || 0), 0)
  const totalMinutes = visitMinutes + travelMinutes
  const hours = Math.floor(totalMinutes / 60)
  const mins = totalMinutes % 60
  const timeText = hours ? `${hours} 小时 ${mins} 分钟` : `${mins} 分钟`
  const warning = totalMinutes > 600 ? `当日游览与通勤总计约 ${timeText}，已超过 10 小时，建议适当精简或调整顺序。` : ''
  return { visitMinutes, travelMinutes, totalDistance, totalMinutes, timeText, warning }
})

async function refreshRoute() {
  const ids = selectedIds.value
  routeError.value = ''
  if (ids.length < 2) { route.value = null; segmentModes.value = []; return }
  const existing = new Map((route.value?.segments || []).map((seg) => [`${seg.start_id}-${seg.end_id}`, seg]))
  const pairs = ids.slice(0, -1).map((startId, idx) => [startId, ids[idx + 1]])
  const missingPairs = pairs.filter(([startId, endId]) => !existing.has(`${startId}-${endId}`))
  if (!missingPairs.length) {
    const segments = pairs.map(([startId, endId]) => existing.get(`${startId}-${endId}`))
    route.value = { ...(route.value || {}), segments }
    segmentModes.value = segments.map((item) => item.travel_mode || 'driving')
    return
  }
  loadingRoute.value = true
  try {
    const fetched = await Promise.all(missingPairs.map(([startId, endId]) => queryRoute({ attraction_ids: [startId, endId] })))
    fetched.forEach((res) => res.segments.forEach((seg) => existing.set(`${seg.start_id}-${seg.end_id}`, seg)))
    const segments = pairs.map(([startId, endId]) => existing.get(`${startId}-${endId}`))
    route.value = { ...(fetched[0] || route.value || {}), segments }
    segmentModes.value = segments.map((item) => item.travel_mode || 'driving')
  }
  catch (error) { routeError.value = error.message }
  finally { loadingRoute.value = false }
}
async function changeSegmentMode(index, mode) {
  const ids = selectedIds.value
  if (index < 0 || index >= ids.length - 1) return
  routeError.value = ''
  loadingRoute.value = true
  try {
    const res = await queryRoute({ attraction_ids: [ids[index], ids[index + 1]], segment_modes: [mode] })
    if (res.segments?.[0] && route.value?.segments) {
      const nextSegments = [...route.value.segments]
      nextSegments[index] = res.segments[0]
      route.value = { ...route.value, segments: nextSegments }
      segmentModes.value = nextSegments.map((item) => item.travel_mode || 'driving')
    }
  }
  catch (error) { routeError.value = error.message }
  finally { loadingRoute.value = false }
}
watch(selectedIds, refreshRoute, { immediate: true })
</script>

<template>
  <section class="day-plan">
    <header><h3>第 {{ day.day }} 天</h3><span>{{ day.attractions.length }} 个景点 · 预计总耗时 {{ scheduleSummary.timeText }}（含路程 {{ (scheduleSummary.totalDistance / 1000).toFixed(1) }} 公里）</span></header>
    <p v-if="scheduleSummary.warning" class="feedback error" role="status">{{ scheduleSummary.warning }}</p>
    <AttractionPicker :attractions="attractions" :selected-ids="selectedIds" @add="emit('add', $event)" />
    <p v-if="!details.length" class="empty">暂未安排景点。</p>
    <div class="attraction-list">
      <AttractionCard v-for="(item, index) in details" :key="item.attraction_id" :attraction="item.attraction" :order="item.order" :is-first="index === 0" :is-last="index === details.length - 1" @move="emit('move', { index, delta: $event })" @remove="emit('remove', $event)" />
    </div>
    <RouteInfo :route="route" :details="details" :loading="loadingRoute" :error="routeError" @change-mode="changeSegmentMode" />
    <PosterPreview :day="day" :details="details" :route="route" />
  </section>
</template>
