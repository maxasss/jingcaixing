# 图层定位和 GSAP 接入说明

## 1. 画布坐标

宫门和景物出自 **1672×941** 的图像，全部 PNG 图层按 `layers.json` 已裁剪为本地边界矩形，JSON 中的 `left/top/width/height` 是**在完整画布中放置**时的绝对像素坐标；百分比属性适合响应式归一化画布。

实现建议：把 Hero 艺术区建成一个 `aspect-ratio:1672/941` 的容器，依照 JSON 的百分比坐标用 absolute 放入层。不要把各个 PNG 都设置 `width:100%;height:100%`，否则裁剪后的图层会被误拉伸。

示例伪代码：

```js
const styleFor = layer => ({
  position: 'absolute',
  left: `${layer.left_percent}%`, top: `${layer.top_percent}%`,
  width: `${layer.width_percent}%`, height: `${layer.height_percent}%`,
});
```

注意上例只用于解释定位逻辑；请按现有框架实现图片加载、状态和布局。

## 2. 图层关系（下 → 上）

1. 纸张/拼贴基础：`02_hero/background/collage-base.webp`（**补色背景，有修补区域**）
2. 金色太阳：`gold-sun.png`
3. 故宫建筑：`palace-architecture.png`
4. 金色飘带：`gold-ribbon-extracted.png`
5. 左右宫门：`door-left.png`、`door-right.png`
6. 新增云点：`03_vector_decor/cloud-dots-left.svg`、`cloud-dots-right.svg`（建议主动画）
7. 文字、按钮和滚动提示：**真实 HTML 元素**。

保真不出错方案：优先用 `hero-open.webp` 做完整画面背景，禁用动画情况下即已符合视觉稿。开发复杂层级时，先独立测试每层，再用背景渐隐过渡切换到图层组合。

## 3. 滚动动画时间线建议

- 0–20%：关闭的大门视觉静止、祥云缓慢运动。注意：当前原画门已打开，真正闭门需要新绘制正面门板和门板背面；**不要把原画门旋转/拉伸成“完美闭门”**。
- 20–50%：镜头 scale 从 1 到约 1.25；左右门绕外侧门轴产生方向相反的 3D 旋转；点云横移。
- 50–80%：镜头继续向前推，门板掠过两边，宫殿逐渐放大，祥云速度加快；检查透视与层级防止穿帮。
- 80–100%：内容区渐显，pin 释放，进入下方表单。

**所有运动为建议，不是本包已经实现的效果。** 在 GSAP 中使用 ScrollTrigger `scrub:true`、`pin:true`，保证反向滚动可逆。不需要制作 GIF。

## 4. 旋转轴与重要修图提示

真实门轴应在左右门的外沿：左门 `transform-origin: left center`、右门 `transform-origin: right center`。但**当前透明图层是“门已打开”的透视形状**，不是正面闭门纹理，真实闭门效果尚需补绘。建议先完成线性滚动原型，确认相机移动方式后再重绘闭门材质。

被门板遮挡的宫殿/地面不在原图中；`collage-base.webp` 用大色块填充的区域可用于过渡遮挡，不能用于近距离推入拍摄式视觉。最终需要可延展门后景素材。

## 5. 文件系统与浏览器加载

素材包不是网页源代码。将 `02_hero`、`03_vector_decor` 拷贝至前端项目的 `public/assets/jingcaixing/`，保持内部目录。运行网站开发服务器，再访问资源，不要在 HTML 里硬编码本机 `/mnt/data` 路径。

如果 HTML 能显示但 PNG 丢失，请使用浏览器开发者工具 Network 检查是否 404；相对路径、大小写、项目 `public` 规则要一致。
