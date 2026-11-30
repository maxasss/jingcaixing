<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { listAttractions } from '../api/attractions'
import { addAttraction, deleteAttraction, generatePlan } from '../api/plans'
import PlanForm from '../components/PlanForm.vue'
import DayPlan from '../components/DayPlan.vue'

gsap.registerPlugin(ScrollTrigger)
const itinerary = ref(null), attractions = ref([]), error = ref(''), editing = ref(false), generating = ref(false)
const story = ref(null), sticky = ref(null), world = ref(null), doorLeft = ref(null), doorRight = ref(null), cloudNear = ref(null), cloudMid = ref(null), cloudFar = ref(null), palace = ref(null), gateFrame = ref(null), heroTitle = ref(null), scrollCue = ref(null), transitionWash = ref(null), transitionContent = ref(null)
let animationContext, gateTimeline
function save(value) { itinerary.value = value; sessionStorage.setItem('itinerary', JSON.stringify(value)) }
function resetItinerary() { itinerary.value = null; window.sessionStorage.removeItem('itinerary') }
function scrollTo(id) { document.querySelector(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' }) }
function sizeWorld() { const k = Math.max(window.innerWidth / 1672, window.innerHeight / 941); gsap.set(world.value, { width: 1672 * k, height: 941 * k, xPercent: -50, yPercent: -50 }) }
function setupGateStory() {
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  sizeWorld()
  animationContext = gsap.context(() => {
    if (reducedMotion) {
      gsap.set([doorLeft.value, doorRight.value, gateFrame.value, heroTitle.value, scrollCue.value], { autoAlpha: 0 })
      gsap.set(transitionWash.value, { autoAlpha: 1 })
      gsap.set(transitionContent.value, { autoAlpha: 1 })
      return
    }
    const tl = gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: { trigger: story.value, start: 'top top', end: '+=300%', scrub: true, pin: sticky.value, anticipatePin: 1, invalidateOnRefresh: true } })
    gateTimeline = tl
    tl.set(doorLeft.value, { transformOrigin: '0% 50%', rotationY: 0 })
      .set(doorRight.value, { transformOrigin: '100% 50%', rotationY: 0 })
      .to(world.value, { scale: 1.08, duration: .20 }, 0)
      .to(heroTitle.value, { autoAlpha: 0, y: -56, duration: .18 }, .03)
      .to(scrollCue.value, { autoAlpha: 0, duration: .12 }, .03)
      .to(doorLeft.value, { rotationY: 95, duration: .45 }, .20)
      .to(doorRight.value, { rotationY: -95, duration: .45 }, .20)
      .to(world.value, { scale: 1.76, duration: .45 }, .20)
      .to(cloudNear.value, { x: -170, y: 34, scale: 1.25, duration: .68 }, .03)
      .to(cloudMid.value, { x: 155, y: -25, duration: .68 }, .03)
      .to(cloudFar.value, { x: -65, y: 22, scale: 1.05, duration: .68 }, .03)
      .to(palace.value, { y: -12, duration: .68 }, .03)
      .to(world.value, { scale: 3.1, duration: .23 }, .65)
      .to([doorLeft.value, doorRight.value], { autoAlpha: 0, duration: .18 }, .78)
      .to(gateFrame.value, { autoAlpha: 0, duration: .18 }, .76)
      .to(transitionWash.value, { autoAlpha: 1, duration: .23 }, .65)
      .to(transitionContent.value, { autoAlpha: 1, y: 0, duration: .10 }, .87)
  }, sticky.value)
}
function refreshGate() { sizeWorld(); ScrollTrigger.refresh() }
function scrollLikeWheel(target, duration = 1200) {
  const start = window.scrollY
  const distance = target - start
  const startedAt = performance.now()
  const tick = (now) => {
    const progress = Math.min(1, (now - startedAt) / duration)
    const eased = 1 - Math.pow(1 - progress, 3)
    window.scrollTo(0, start + distance * eased)
    if (progress < 1) requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)
}
function openGate() {
  const trigger = gateTimeline?.scrollTrigger
  if (trigger) scrollLikeWheel(trigger.start + (trigger.end - trigger.start) * .88)
}
async function submit(data) { generating.value = true; error.value = ''; try { save(await generatePlan(data)); await nextTick(); scrollTo('#itinerary') } catch (e) { error.value = `生成行程失败：${e.message}` } finally { generating.value = false } }
async function edit(day, attractionId, operation) { if (!itinerary.value) return; editing.value = true; error.value = ''; try { const request = { itinerary: itinerary.value, day, attraction_id: attractionId }; save(operation === 'add' ? await addAttraction(request) : await deleteAttraction(request)) } catch (e) { error.value = `更新行程失败：${e.message}` } finally { editing.value = false } }
function moveAttraction(dayNumber, { index, delta }) {
  const targetDay = itinerary.value?.daily_plans?.find((item) => item.day === dayNumber)
  if (!targetDay) return
  const nextIndex = index + delta
  if (nextIndex < 0 || nextIndex >= targetDay.attractions.length) return
  const list = [...targetDay.attractions]
  ;[list[index], list[nextIndex]] = [list[nextIndex], list[index]]
  targetDay.attractions = list.map((item, idx) => ({ ...item, order: idx + 1 }))
  save({ ...itinerary.value })
}
onMounted(async () => { setupGateStory(); window.addEventListener('resize', refreshGate, { passive: true }); try { attractions.value = await listAttractions(); const cached = sessionStorage.getItem('itinerary'); if (cached) itinerary.value = JSON.parse(cached) } catch (e) { error.value = `无法加载景点资料：${e.message}` } })
onBeforeUnmount(() => { window.removeEventListener('resize', refreshGate); animationContext?.revert() })
</script>

<template>
  <main class="site-shell">
    <section ref="story" class="gate-story" aria-label="故宫穿门首页视觉">
      <div ref="sticky" class="gate-sticky">
        <div ref="transitionWash" class="gate-transition-wash" aria-hidden="true"></div>
        <div ref="transitionContent" class="gate-transition-content">
          <p>THE JOURNEY BEGINS</p>
          <h2>京彩之旅，由此开启</h2>
          <span>让每一次到访，都成为有故事的旅程</span>
          <button type="button" @click="scrollTo('#planner')">进入智能行程规划 ↓</button>
        </div>
        <div ref="world" class="scene-stack" aria-hidden="true">
          <img class="scene-layer scene-base" src="/assets/jingcaixing-v3/02_hero_raster/palace-scene-unobstructed.webp" alt="" />
          <img ref="cloudFar" class="scene-layer cloud-far" src="/assets/jingcaixing-v3/03_hero_svg/cloud-far.svg" alt="" />
          <img ref="palace" class="scene-layer palace-layer" src="/assets/jingcaixing-v3/02_hero_raster/palace-architecture-alpha.png" alt="" />
          <img class="scene-layer ribbon-layer" src="/assets/jingcaixing-v3/03_hero_svg/gold-ribbon.svg" alt="" />
          <img ref="cloudMid" class="scene-layer cloud-mid" src="/assets/jingcaixing-v3/03_hero_svg/cloud-mid.svg" alt="" />
          <img class="gate-wall gate-wall-left gate-wall-v4" src="/assets/jingcaixing-gate-v4/hero-wall-left.png" alt="" /><img class="gate-wall gate-wall-right gate-wall-v4" src="/assets/jingcaixing-gate-v4/hero-wall-right.png" alt="" />
          <div class="gate-plane gate-plane-v4"><img ref="doorLeft" class="gate-door gate-door-left gate-door-v4" src="/assets/jingcaixing-gate-v4/hero-door-left-half.png" alt="" /><img ref="doorRight" class="gate-door gate-door-right gate-door-v4" src="/assets/jingcaixing-gate-v4/hero-door-right-half.png" alt="" /></div>
          <img ref="gateFrame" class="gate-frame gate-frame-v4" src="/assets/jingcaixing-gate-v4/hero-gate-frame.png" alt="" />
          <img ref="cloudNear" class="scene-layer cloud-near" src="/assets/jingcaixing-v3/03_hero_svg/cloud-near.svg" alt="" />
        </div>
        <nav class="top-nav" aria-label="主导航"><a class="brand" href="#home" @click.prevent="scrollTo('#home')"><img src="/assets/jingcaixing/03_vector_decor/logo-palace.svg" alt="" /><span class="brand-name">京彩行</span><i></i><small>旅行智能规划系统</small></a><div class="nav-links"><a class="active" href="#home" @click.prevent="scrollTo('#home')">首页</a><a href="#planner" @click.prevent="scrollTo('#planner')">智能规划</a><a href="#itinerary" @click.prevent="scrollTo('#itinerary')">本次行程</a></div></nav>
        <div id="home" ref="heroTitle" class="hero-copy"><p class="hero-eyebrow">BEIJING · INTELLIGENT JOURNEY</p><h1 class="jcx-hero-title">一城千年 · 一程京彩</h1><button class="hero-cta" type="button" @click="openGate">开启京彩之旅 <span>›</span></button></div>
        <div ref="scrollCue" class="scroll-cue"><span>向下探索</span><img src="/assets/jingcaixing/03_vector_decor/scroll-cue.svg" alt="向下" /></div>
      </div>
    </section>
    <section id="planner" class="planner-section section-paper"><img class="planner-corner" src="/assets/jingcaixing-v3/04_ui_svg/cloud-curves.svg" alt="" /><div class="section-heading"><span>INTELLIGENT PLANNING</span><h2>为你定制北京之旅</h2><p>告诉我们你的偏好，AI 将生成每日行程、路线与导览海报。</p></div><PlanForm :loading="generating" :attractions="attractions" @submit="submit" @dates-change="resetItinerary" /><p v-if="error" class="feedback error" role="alert">{{ error }} <button type="button" @click="scrollTo('#planner')">重新尝试</button></p><p v-if="editing" class="feedback notice">正在同步更新行程、路线与海报…</p></section>
    <section id="itinerary" class="itinerary-section"><div class="section-heading"><span>YOUR BEIJING ITINERARY</span><h2>{{ itinerary ? '你的京彩行程' : '行程将在这里展开' }}</h2><p>{{ itinerary ? '可随时调整景点，地图交通与导览海报会自动刷新。' : '完成条件配置后，让 AI 为你排出一程北京。' }}</p></div><div v-if="!itinerary" class="empty-itinerary"><img src="/assets/jingcaixing/03_vector_decor/stamp-route.svg" alt="" /><p>尚未生成行程</p><button type="button" @click="scrollTo('#planner')">去配置旅行条件</button></div><div v-else class="day-grid"><DayPlan v-for="day in itinerary.daily_plans" :key="day.day" :day="day" :attractions="attractions" @add="edit(day.day, $event, 'add')" @remove="edit(day.day, $event, 'delete')" @move="moveAttraction(day.day, $event)" /></div></section>
  </main>
</template>
