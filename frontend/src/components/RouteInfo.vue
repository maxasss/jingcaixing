<script setup>
const props = defineProps({ route: { type: Object, default: null }, details: { type: Array, default: () => [] }, loading: Boolean, error: { type: String, default: '' } })
const emit = defineEmits(['change-mode'])
const amapModeMap = { driving: 'car', transit: 'bus', walking: 'walk' }
function amapUrl(segment) {
  const start = props.details.find((item) => item.attraction_id === segment.start_id)?.attraction
  const end = props.details.find((item) => item.attraction_id === segment.end_id)?.attraction
  if (!start || !end) return ''
  const mode = amapModeMap[segment.travel_mode] || 'car'
  return `https://uri.amap.com/navigation?from=${start.longitude},${start.latitude},${encodeURIComponent(start.name)}&to=${end.longitude},${end.latitude},${encodeURIComponent(end.name)}&mode=${mode}&callnative=0`
}
</script>

<template>
  <div class="route-info">
    <h4>路线与交通</h4>
    <p v-if="loading">正在刷新路线信息…</p>
    <p v-else-if="error" class="error">{{ error }}</p>
    <p v-else-if="!route || !route.segments.length">添加至少两个景点后显示路线。</p>
    <ol v-else>
      <li v-for="(segment, index) in route.segments" :key="`${segment.start_id}-${segment.end_id}`">
        <span>{{ segment.distance_meters }} 米 · 约 {{ segment.estimated_minutes }} 分钟：{{ segment.traffic_info }}</span>
        <select
          class="route-mode-select"
          :value="segment.travel_mode || 'driving'"
          aria-label="选择交通方式"
          @change="emit('change-mode', index, $event.target.value)"
        >
          <option value="driving">驾车</option>
          <option value="transit">公共交通</option>
          <option value="walking">步行</option>
        </select>
        <a
          v-if="amapUrl(segment)"
          :href="amapUrl(segment)"
          target="_blank"
          rel="noopener noreferrer"
          class="route-detail-link"
        >查看交通详情</a>
      </li>
    </ol>
  </div>
</template>
