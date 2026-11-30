请使用 `jingcaixing_gate_replacement_pack_v4` 中的素材替换首页首屏的宫门区域。

## 必做替换
1. 用 `assets/hero-wall-left.png` 替换左侧宫墙。
2. 用 `assets/hero-wall-right.png` 替换右侧宫墙。
3. 用 `assets/hero-gate-frame.png` 替换中央门框。
4. 将原先整张门图替换为两张独立门扇：
   - `assets/hero-door-left-half.png`
   - `assets/hero-door-right-half.png`

## 布局要求
- 左宫墙和右宫墙分别贴合在中央门框两侧，顶部屋檐与门框屋顶高度协调。
- 门扇位于门框内部，闭合时两门在中心对齐。
- 禁止把门扇、门框、宫墙再合并成单张背景图。

## 动画要求
- 使用 GSAP + ScrollTrigger。
- 滚动时先轻微镜头推进，再让左右门扇分别绕外侧边开启。
- 向上滚动时门扇反向关闭。

## 不要做的事
- 不要把标题做成图片。
- 不要把日历、表单、景点状态做成图片。
- 不要改坏现有响应式布局。
