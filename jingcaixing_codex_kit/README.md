# 京彩行 · Codex 网页素材包

这是为「京彩行——旅行智能规划系统」准备的**设计参考 + 可复用视觉素材**，供 Codex 在现有项目内搭建网页。它不是源码项目，也不是已经实现的 Web 页面。

## 从哪里开始

1. 看 `01_reference/homepage_mockup.png`：**最终视觉效果示意图**，包含导航、标题、故宫宫门、旅游条件面板、行程预览。**请勿直接把这张带文字的图当网页背景**，否则按钮和文字无法交互。
2. 看 `01_reference/original_palace_collage.png`：未带任何网页 UI 的**故宫拼贴插画原图**，用于首屏视觉。
3. 看 `02_hero/background/hero-open.webp`：优化后的首屏已开门画面；`collage-base.webp` 是拆去门及建筑后的**补色背景**，仅限作遮挡或过渡底层，存在补绘痕迹。
4. 在 `02_hero/layers/` 查看分层 PNG：左/右门、故宫建筑、太阳、点云、飘带均为**独立透明图片**，可以分别进行 CSS/GSAP 变换。
5. 看 `02_hero/layers.json`：各透明图层在原图 1672×941 坐标系内的**像素与百分比摆放位置**。不能把裁剪图层全部设置为 center center。
6. `03_vector_decor/` 是**可编辑 SVG**：点云、徽标、飘带、印章和路线装饰。
7. 直接将 `05_codex/CODEX_TASK.md` 交给 Codex，并让 Codex 读取本目录。

## 文件目录

```text
jingcaixing_codex_kit/
  01_reference/
    homepage_mockup.png           # 生成的完整网页示意图，只有设计参考作用
    original_palace_collage.png   # 用户指定故宫拼贴图（高清原稿）
  02_hero/
    background/
      hero-open.webp              # 插画整图，适合作无动画静态底图和降级显示
      collage-base.webp           # 背景补色图，不是完美无人物/无门的原始摄影
      paper-texture.webp          # 取自原始拼贴的纸张纹理小样
    layers/
      door-left.png
      door-right.png
      palace-architecture.png
      gold-sun.png
      cloud-dots-extracted.png
      gold-ribbon-extracted.png
    layers.json                    # 裁剪图层精确坐标，原画布 1672×941
  03_vector_decor/
    logo-palace.svg
    seal-beijing.svg
    cloud-dots-left.svg
    cloud-dots-right.svg
    cloud-swish.svg
    ornament-corner.svg
    stamp-route.svg
    scroll-cue.svg
  04_style/
    design-tokens.css
    design-tokens.json
  05_codex/
    CODEX_TASK.md                 # 发给 Codex 的任务说明
    LAYER_USAGE.md                # 图层接入说明及滚动逻辑
  06_preview/
    layer-atlas.jpg                # 透明图层速览
    color-palette.png             # 配色速览
```

## 重要的真实性限制

- 此包的**门、故宫建筑、太阳、飘带**来自已打开宫门的 PNG 图像可见区域提取，保留细节但**并非全矢量 SVG**。其中原画遮挡区域不存在，所以不会自动补出门板背面或被遮住的完整景物。
- 旧图层中的门板有少量点云与撕纸纹样穿过的残留，`cloud-dots-extracted.png` 也可能夹杂边缘噪点；**推荐将可编辑的 `cloud-dots-*.svg` 作为主要动画点云**。
- 如果要**无穿帮的 3D 门轴旋转+镜头穿门**，必须另补门板背面与闭门画面，并绘制门后完整背景；不能从一张开门图无损推导出来。
- 初版可用开门背景静态图作为原图保真 fallback，再逐步叠加已拆的门与矢量祥云来验证滚动进度。不要用当前补色背景假装已经完成影视级效果。
- 设计稿是 1199×1312 的纵向完整首页示意；独立宫门素材来自 **1672×941 横向插画**，二者**坐标系统不同**。

## 建议开发顺序

先还原网页导航、首屏视觉和「为你定制北京之旅」表单 → 再接行程展示卡片与地图/海报入口 → 最后添加 GSAP ScrollTrigger 的滚动穿门效果。每步保持网页可用、可回滚、可在手机端降级。

## 出处/用途

基于本次对话生成的「京彩行」设计示意图，以及此前用户指定的故宫朱红宫门拼贴插画与已有分层透明文件，重新整理为 Codex 开发交付素材。
