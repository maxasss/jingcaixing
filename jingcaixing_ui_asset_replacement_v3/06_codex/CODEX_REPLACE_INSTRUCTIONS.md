# Codex 置换任务：京彩行 2026 日历版首页，替换旧页面素材（不要重新做整张图）

工作目录里有 `jingcaixing_ui_asset_replacement_v3/`，请先阅读 `README_素材与使用说明.md`、`06_codex/LAYER_MANIFEST.json`、`06_codex/CALENDAR_DATABASE_INTEGRATION.md`、`05_styles/jingcaixing-theme.css`。

## 0. 开始前必须做
1. 检查项目真实技术栈、首页源文件、现有 GSAP ScrollTrigger / 行程表单 / 景点数据库，不要先假设 React。
2. 保存旧首页代码或单独提交 git checkpoint；此任务按组件逐一替换，**不替换已有 API 核心，不修改与首页无关功能**。
3. 分清目录：`01_reference_only` 只能看设计，**绝不能把完整 mockup 截图作为网页背景或整屏 `<img>`**。

## 1. 素材接入
- 将 `02_hero_raster`, `03_hero_svg`, `04_ui_svg` 放入项目静态文件目录，例如 `public/assets/jingcaixing/`，保留文件名；实际按项目构建工具确定路径。
- 将 `05_styles/jingcaixing-theme.css` 作为 CSS 变量引入，不覆盖项目全局不相关样式。
- 关闭状态：最底层为米白宣纸 + 藏蓝拼贴天空；左右延伸 `03_hero_svg/palace-wall-{left,right}-scalable.svg`，中间展示左右朱红门 `02_hero_raster/door-*-front-alpha.png`；门框在门板上层，`gate-frame-detailed-fallback.svg` 或手工组合 `gate-roof-ornament-alpha.png` + `gate-*-pillar-alpha.png`。
- 想最大程度贴近最新截图，可使用 `02_hero_raster/palace-wall-*-native.webp` 作为静态可见宫墙艺术边缘；这是独立装饰片段，不适合无限放大，动态滚动阶段建议替换/叠加独立 SVG 宫墙。
- 开门后背后背景使用 `palace-scene-unobstructed.webp`，**不要把门绘制在背景图里面**；故宫近景可另以 `palace-architecture-alpha.png` 低幅视差移动。
- 云点分别用 `cloud-far.svg`, `cloud-mid.svg`, `cloud-near.svg` 独立运动；不要将所有云点合并为一张 PNG。
- 补充撕纸下沿 `paper-torn-transition.svg` 与 `vermillion-collage-edge.svg`。

## 2. 关闭 → 靠近 → 开门 → 穿门
- 正面门板各自独立 DOM 图层，外侧门轴变换 (`transform-origin: left center` / `right center`)，背面分别用 `door-left-back.jpg` / `door-right-back.jpg`，加 CSS `backface-visibility`。
- 创建一个 `perspective` 容器，通过 GSAP/ScrollTrigger 的 `scrub: true`、`pin: true` 把下滑距离映射到镜头 scale、门板 `rotationY`、点云位移/opacity。
- 关闭初始帧左右宫墙始终与门框接合，不出现不合理的纯红/黄色块。门框上方预留标题，不允许门框遮挡标题。
- 建议阶段：0–20% 靠近门；20–65% 门旋转打开；65–90% 门框迅速从两侧掠过、故宫放大；90–100% 平滑交给旅程配置区域；反向滚动可复位。
- 不要用 GIF 或 MP4 来冒充滚动驱动交互；尊重 `prefers-reduced-motion`，移动设备降级。

## 3. 文字及按钮必须是活组件
- Logo 顶部左侧“京彩行 | 旅行智能规划”，站点导航仍然真实链接。
- 标题“一城千年 · 一程京彩”使用真实 `<h1>`，并引入 `.jcx-hero-title`；文字不烘焙进图片，避免错别字和失去可访问性。
- 主标题放在门头**上方的藏蓝天空区域**，不要让字压在门扇上；移动端允许分行。
- 旅程配置卡/日历弹层/景点开放匹配卡，使用真实 HTML 结构、可键盘操作的表单控件。卡片框可引用 `04_ui_svg/card-frame-ornate.svg` 作为背景装饰，内容必须是 DOM 文本。
- 采用提供的 SVG icon 作为可替换图标：icon-calendar/history/nature/food/leaf/pace/bolt/check/warning/info/route 等。
- 主要 CTA 使用真实 `<button>` 配背景 `gold-action-button-frame.svg`。

## 4. 关键功能：游玩天数替换为日期范围
- 把旧的天数 pill 选择器**彻底换成“出行日期”起止日历**，选择后**自动计算天数（含首尾）**，允许 1–7 天，不能让天数与日期范围出现两个冲突数据源。
- 把日期范围提交给现有行程规划入口；保持既有 interests / pace 选择参数。
- 先检查数据库字段及查询代码，再按 `06_codex/CALENDAR_DATABASE_INTEGRATION.md` 补充景点每周开放规律 + 特殊开放/闭馆日期；新的查询必须给用户展示真实可核验数据。
- 对景点/日期逐一计算 open/partial/closed/unknown；缺数据必须是 unknown，不能写死“故宫 5 月 1–3 日正常开放”等模拟信息。
- 若行程已有结果，修改日期必须重新校验并刷新地图、海报展示，旧结果不能保持有效。

## 5. 页面验收要求
- 桌面：1440×900 / 1920×1080 检查关闭和旋转中帧；移动：390×844 / 768×1024 检查裁切与触控滚动。
- 用浏览器逐帧检查门轴、宫墙连接、门后透视、近景祥云，不允许漏出大块红色/黄色调试占位。
- 日历可以选择 1 天和 7 天；不允许 8 天；更换日期时查询与行程都会更新，未知开放状态明确提示。
- 视觉对照 `01_reference_only/visual_reference_DO_NOT_USE_AS_BACKGROUND.png`，但不得截图覆盖 UI。
- 构建通过。完成后回报实际修改文件、启动命令、尚需补绘问题。

## 快速复制（类 Unix 项目，按实际目录调整）
```bash
mkdir -p public/assets/jingcaixing
cp -R jingcaixing_ui_asset_replacement_v3/02_hero_raster public/assets/jingcaixing/
cp -R jingcaixing_ui_asset_replacement_v3/03_hero_svg public/assets/jingcaixing/
cp -R jingcaixing_ui_asset_replacement_v3/04_ui_svg public/assets/jingcaixing/
```

## 资源路径示例
```text
/assets/jingcaixing/02_hero_raster/palace-scene-unobstructed.webp
/assets/jingcaixing/02_hero_raster/door-left-front-alpha.png
/assets/jingcaixing/02_hero_raster/door-right-front-alpha.png
/assets/jingcaixing/03_hero_svg/cloud-near.svg
/assets/jingcaixing/04_ui_svg/icon-calendar.svg
```
