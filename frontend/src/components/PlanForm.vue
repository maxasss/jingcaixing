<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { getAttractionAvailability } from '../api/attractions'

const props = defineProps({ loading: Boolean, attractions: { type: Array, default: () => [] } })
const emit = defineEmits(['submit', 'dates-change'])
const form = reactive({ interests: ['历史人文'], pace: '适中' })
const today = new Date()
const dateText = (value) => `${value.getFullYear()}-${String(value.getMonth() + 1).padStart(2, '0')}-${String(value.getDate()).padStart(2, '0')}`
const addDays = (value, count) => new Date(value.getFullYear(), value.getMonth(), value.getDate() + count)
const startDate = ref(dateText(today)), endDate = ref(dateText(addDays(today, 2)))
const displayMonth = ref(new Date(today.getFullYear(), today.getMonth(), 1))
const availability = ref([]), availabilityError = ref(''), checking = ref(false)
let initializedDates = false
const choices = [{ name: '历史人文', icon: 'icon-history.svg' }, { name: '自然风光', icon: 'icon-nature.svg' }, { name: '美食探店', icon: 'icon-food.svg' }]
const paceChoices = [{ name: '轻松', icon: 'icon-leaf.svg' }, { name: '适中', icon: 'icon-pace.svg' }, { name: '紧凑', icon: 'icon-bolt.svg' }]
const days = computed(() => Math.round((new Date(`${endDate.value}T12:00:00`) - new Date(`${startDate.value}T12:00:00`)) / 86400000) + 1)
const candidateAttractions = computed(() => props.attractions.filter((item) => form.interests.includes(item.category)).slice(0, 6))
const months = computed(() => [0, 1].map((offset) => new Date(displayMonth.value.getFullYear(), displayMonth.value.getMonth() + offset, 1)))
const statusByDate = computed(() => {
  const map = new Map()
  for (const item of availability.value) {
    const list = map.get(item.date) || []; list.push(item.status); map.set(item.date, list)
  }
  return new Map([...map].map(([day, states]) => [day, states.includes('closed') ? 'closed' : states.includes('partial') ? 'partial' : states.length && states.every((state) => state === 'open') ? 'open' : 'unknown']))
})
const candidateSummary = computed(() => candidateAttractions.value.map((attraction) => {
  const states = availability.value.filter((item) => item.attraction_id === attraction.attraction_id).map((item) => item.status)
  const status = states.includes('closed') ? 'closed' : states.includes('partial') ? 'partial' : states.length && states.every((state) => state === 'open') ? 'open' : 'unknown'
  return { ...attraction, status }
}))
function calendarDays(month) {
  const first = new Date(month.getFullYear(), month.getMonth(), 1), leading = (first.getDay() + 6) % 7
  const total = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate()
  return Array.from({ length: Math.ceil((leading + total) / 7) * 7 }, (_, index) => {
    const day = index - leading + 1
    return day > 0 && day <= total ? new Date(month.getFullYear(), month.getMonth(), day) : null
  })
}
function inRange(value) { const text = dateText(value); return text >= startDate.value && text <= endDate.value }
function selectDate(value) {
  const selected = dateText(value)
  if (selected < dateText(today)) return
  if (!startDate.value || (startDate.value && endDate.value)) { startDate.value = selected; endDate.value = '' }
  else {
    const gap = Math.round((new Date(`${selected}T12:00:00`) - new Date(`${startDate.value}T12:00:00`)) / 86400000) + 1
    if (gap < 1 || gap > 7) { startDate.value = selected; endDate.value = '' } else endDate.value = selected
  }
}
function moveMonth(offset) { displayMonth.value = new Date(displayMonth.value.getFullYear(), displayMonth.value.getMonth() + offset, 1) }
function statusText(status) { return ({ open: '开放', partial: '部分开放', closed: '闭馆', unknown: '待确认' })[status] }
function calendarDayClass(day) {
  if (!day) return ['calendar-day']
  const text = dateText(day)
  return ['calendar-day', `status-${statusByDate.value.get(text) || 'unknown'}`, { selected: inRange(day), edge: text === startDate.value || text === endDate.value }]
}
async function refreshAvailability() {
  if (!endDate.value || !candidateAttractions.value.length) { availability.value = []; return }
  checking.value = true; availabilityError.value = ''
  try { availability.value = await getAttractionAvailability({ startDate: startDate.value, endDate: endDate.value, ids: candidateAttractions.value.map((item) => item.attraction_id) }) }
  catch (error) { availability.value = []; availabilityError.value = `开放信息暂不可用：${error.message}` }
  finally { checking.value = false }
}
function submit() { if (endDate.value && days.value >= 1 && days.value <= 7 && form.interests.length) emit('submit', { start_date: startDate.value, end_date: endDate.value, interests: [...form.interests], pace: form.pace }) }
watch([startDate, endDate], ([start, end]) => {
  if (!end) { availability.value = []; return }
  refreshAvailability()
  if (initializedDates) emit('dates-change')
  initializedDates = true
}, { immediate: true })
watch(() => form.interests.join(','), refreshAvailability)
watch(() => props.attractions.length, refreshAvailability)
</script>

<template>
  <form class="journey-form journey-form-v3" @submit.prevent="submit">
    <div class="form-row date-row"><div class="form-label"><img src="/assets/jingcaixing-v3/04_ui_svg/icon-calendar.svg" alt="" /><span>出行日期</span></div><div class="date-summary"><span>{{ startDate }}</span><b>至</b><span>{{ endDate || '请选择结束日期' }}</span><em v-if="endDate">共 {{ days }} 天</em></div></div>
    <div class="calendar-panel jcx-panel"><div class="calendar-header"><button type="button" aria-label="上个月" @click="moveMonth(-1)">‹</button><strong>选择出行日期</strong><small>{{ checking ? '正在核对景点开放信息…' : '请选择连续 1–7 天' }}</small><button type="button" aria-label="下个月" @click="moveMonth(1)">›</button></div><div class="months"><section v-for="month in months" :key="month.toISOString()"><h4>{{ month.getFullYear() }}年{{ month.getMonth() + 1 }}月</h4><div class="weekdays"><span v-for="day in ['一','二','三','四','五','六','日']" :key="day">{{ day }}</span></div><div class="calendar-grid"><button v-for="(day, index) in calendarDays(month)" :key="index" type="button" :disabled="!day || dateText(day) < dateText(today)" :class="calendarDayClass(day)" @click="day && selectDate(day)">{{ day?.getDate() }}</button></div></section></div><div class="calendar-legend jcx-calendar-legend"><span><i class="open"></i>开放</span><span><i class="partial"></i>部分开放</span><span><i class="closed"></i>闭馆</span><span><i class="unknown"></i>待确认</span></div></div>
    <p v-if="availabilityError" class="form-tip">{{ availabilityError }}</p>
    <div class="form-row"><div class="form-label"><span>♡</span><span>兴趣偏好</span></div><div class="interest-options"><label v-for="item in choices" :key="item.name" class="interest-card" :class="{ selected: form.interests.includes(item.name) }"><input v-model="form.interests" type="checkbox" :value="item.name" /><img :src="`/assets/jingcaixing-v3/04_ui_svg/${item.icon}`" alt="" /><span>{{ item.name }}</span><i>✓</i></label></div></div>
    <div class="form-row"><div class="form-label"><span>◌</span><span>游览节奏</span></div><div class="pace-options"><label v-for="item in paceChoices" :key="item.name" class="pace-card" :class="{ selected: form.pace === item.name }"><input v-model="form.pace" type="radio" :value="item.name" /><img :src="`/assets/jingcaixing-v3/04_ui_svg/${item.icon}`" alt="" /><span>{{ item.name }}</span><i>✓</i></label></div></div>
    <button class="generate-button" :disabled="loading || !endDate || days < 1 || days > 7 || !form.interests.length" type="submit"><img src="/assets/jingcaixing-v3/04_ui_svg/icon-bolt.svg" alt="" />{{ loading ? 'AI 正在生成行程…' : 'AI 生成行程' }}</button>
    <aside class="availability-card jcx-panel"><h3>日期与景点开放匹配</h3><p>状态来自景点开放规则与特殊日期数据；无资料会明确标记待确认。</p><ul><li v-for="item in candidateSummary" :key="item.attraction_id"><span>{{ item.name }}</span><b :class="item.status">{{ statusText(item.status) }}</b></li></ul></aside>
  </form>
</template>
