# 发给 Codex 的任务：精修故宫穿门首屏

我提供了一套真实的分层视觉素材和离线滚动示例，位于 `jingcaixing_refined_v2`。

1. 先阅读 `docs/README.md`，查看 `scroll-preview.html`、`assets/layers.json`、`previews/`；请不要重新绘制几何版宫门，不要把整张参考图当最终背景。
2. 复制 `assets/` 到现有前端项目的 public 路径（按项目现有资产习惯调整），维持原有独立图层；依据 layers.json 在 1672×941 坐标系定位。
3. 页面首次出现时使用 `door-left-front.png` 和 `door-right-front.png` 的正面纹理让双门闭合，门轴分别在左门左侧和右门右侧，不允许有中心缝隙或天空透出。
4. 随滚动先拉近镜头、然后门板绕外侧轴向内旋转；用门背纹理完成背面，避免只用 `scaleX` 假装开门。
5. 镜头通过宫门时继续放大 scene-stack，让门框、门板自然退到屏幕外，独立 `palace-isolated.png` 保持透视连贯；场景底始终铺满整个视口，不能有透明洞。
6. 分别给 `cloud-near.svg`、`cloud-mid.svg`、`cloud-far.svg` 不同速度和方向，云粒子要与门框、门板正确遮挡；轻微 parallax，避免机械同步。
7. 正式实现用 `gsap.timeline({scrollTrigger:{trigger:story, start:'top top',end:'+=300%', scrub:true, pin:true, anticipatePin:1}})`；闭门(0–20%)、拉近开门(20–65%)、穿门(65–88%)、内容进入(88–100%)。反向滚动时精确回放。
8. 进门后进入实际的京彩行智能规划功能，按照既有项目实现 1–7 天、历史人文/自然风光/美食探店、轻松/适中/紧凑以及地图和行程海报入口。
9. 尊重 `prefers-reduced-motion`，移动端检查宫门完整显示与场景居中裁切；优先 transform/opacity；避免主线程滚动卡顿。
10. 不要创建虚假的后端数据或宣称地图/AI 请求成功。保留原有项目功能与 API；运行构建及浏览器逐帧测试，重点截图检查 0/20/40/60/80/100% 的 3D 和层级。

注意：演示原型是原生 JS，方便离线查看；正式接入需以 GSAP ScrollTrigger 取代滚动事件驱动，切勿同时运行双控制器。
