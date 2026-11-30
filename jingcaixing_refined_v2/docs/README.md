# 京彩行 · 故宫穿门视觉素材精修 V2

## 此次修复

- **补绘无遮挡门后场景**：`assets/scene-unobstructed.webp`，保留藏蓝天空、金日、故宫建筑、金色丝带和宣纸撕边；这是新绘制的完整场景，不是从旧 PNG 裁出的残缺背景。
- **重建完整闭门门板**：从指定参考图的原始朱红门板纹理、兽首门环和金钉进行透视校正，再补全边缘，制作为 `door-{left,right}-front.png`。闭门时两片门板能接合；不再靠裁切已打开的图片硬挤回去。
- **门板背面**：`door-{left,right}-back.jpg` 是独立的背面纹理，CSS 中附加了横梁和内框，可用 GSAP 3D 旋转时显示。
- **可分离故宫建筑**：`palace-isolated.png` 是透明建筑层；`scene-base-no-architecture.jpg` 是供动画使用的延展底图：上部建筑后方已进行纹理修补，下部为避免横向断层保留了部分原场景像素。因此建筑层可以独立定位，但不适合脱离底图做大幅横向平移。
- **完整独立祥云**：三个 `.svg` 全是可编辑 `<circle>` 粒子，不是截取半条祥云；`gold-ribbon.svg`、`gate-frame.svg` 为原生矢量。
- **离线可看滚动效果**：`scroll-preview.html` 只依赖相邻 `assets/`，不用依赖在线 GSAP CDN。正式项目请看 `docs/CODEX_INSTRUCTIONS.md` 用 GSAP/ScrollTrigger 重写时间线。

## 打开方法

解压到同一目录，打开 `scroll-preview.html`，滚动页面或浏览器触控板就能体验关闭 → 开门 → 穿门 → 京彩行规划页。需保留 `assets/` 在 HTML 旁边。Chrome 和 Edge 最佳。

## 图层结构

`scene-base-no-architecture.jpg`（带局部保真保护区）→ `cloud-far.svg` → `palace-isolated.png` → `gold-ribbon.svg` → `cloud-mid.svg` → 左右门板 + 背面 → `gate-frame.svg` → `cloud-near.svg` → 网页 UI。

画布 `1672 × 941`；两扇正面门板各 `340×696`，坐标左门 `(496,192)`、右门 `(836,192)`，左右分别以外侧门轴旋转。所有完整画布素材都按这一坐标系导出。`layers.json` 给出定位。

## 保真边界（重要）

这套素材比之前“从开门原图裁切拼合”的方案完整很多，但**不是原画的真实隐藏部分恢复**：门后的建筑图由风格匹配重绘得到，门板边缘及背面经过修补与合成；局部细节不可能与历史上不存在的原始像素完全一致。使用浏览器打开 3D 动画进行逐帧检查，再精修细节。另请测试移动端宽高比和不同缩放倍率。

原画版权和商业使用授权仍需要依据素材来源确认；素材中使用了当前聊天生成的参考图。
