# 京彩行宫门替换素材包 V4

这套素材用于替换首页首屏中不匹配的宫墙、门框与大门。

## 核心文件
- `assets/hero-gate-frame.png`：中央门框（透明背景）
- `assets/hero-wall-left.png`：左侧宫墙（透明背景）
- `assets/hero-wall-right.png`：右侧宫墙（透明背景）
- `assets/hero-door-left-half.png`：左门扇（透明背景）
- `assets/hero-door-right-half.png`：右门扇（透明背景）
- `assets/hero-door-double-closed.png`：完整闭合双门原图
- `assets/preview-assembled.png`：组合比例预览图

## 使用原则
1. 门框、左宫墙、右宫墙、大门必须分别作为独立图层使用。
2. 大门不要再当作一张整图去做开门动画；应使用左右门扇分别绕各自外侧边旋转。
3. 标题“一城千年 · 一程京彩”必须用真实 HTML 文本实现，不要嵌进图片。
4. 日历、按钮、导航、景点开放状态必须用真实前端组件实现，不要截成图。

## 推荐图层顺序
从后到前：
1. 宣纸底色 / 蓝色天空背景
2. 左宫墙、右宫墙
3. 中央门框
4. 左门扇、右门扇
5. 金色祥云 / 点云特效
6. 页面标题、按钮、日历等真实 UI

## 开门动画建议
- 左门：`transform-origin: right center;`
- 右门：`transform-origin: left center;`
- 关闭状态：`rotateY(0deg)`
- 打开状态：左门 `rotateY(-95deg)`；右门 `rotateY(95deg)`
- 父层添加 `perspective: 1400px; transform-style: preserve-3d;`
