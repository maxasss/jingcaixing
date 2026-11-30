/**
 * 京彩行穿门动画 GSAP 接入参考（正式项目使用）
 * 依赖 gsap + ScrollTrigger。将 scroll-preview.html 中的原生滚动监听脚本删除，
 * CSS 中去掉 .story 固定的 height:430vh，.sticky 的 position:sticky 交给 GSAP pin。
 * 所有图层采用相同的 1672x941 原始设计坐标系。
 */
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

const sizeWorld = () => {
  const el = document.querySelector('#world');
  const k = Math.max(window.innerWidth / 1672, window.innerHeight / 941);
  gsap.set(el, {width: 1672 * k, height: 941 * k, xPercent:-50, yPercent:-50});
};
sizeWorld();
window.addEventListener('resize', () => {sizeWorld(); ScrollTrigger.refresh();});

// 兼容减少动态效果的用户；不要强制播放大幅镜头变换。
if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
  gsap.set('#doorLeft', { rotationY: 92, x: -85, opacity:0 });
  gsap.set('#doorRight', { rotationY:-92, x: 85, opacity:0 });
  gsap.set('#gateFrame', { opacity:0 });
  gsap.set('#heroTitle', { opacity:0 });
  gsap.set('#transition', { opacity:1 });
} else {
  const tl=gsap.timeline({defaults:{ease:'none'}, scrollTrigger:{
    trigger:'#story', start:'top top', end:'+=320%', scrub:true,
    pin:'#sticky', anticipatePin:1, invalidateOnRefresh:true
  }});
  tl.set('#doorLeft',{transformOrigin:'0% 50%'},0)
    .set('#doorRight',{transformOrigin:'100% 50%'},0)
    .to('#heroTitle',{autoAlpha:0,y:-56,duration:.20},.03)
    .to('#world',{scale:1.08,duration:.18},.05)
    .to('#doorLeft',{rotationY:96,duration:.62},.18)
    .to('#doorRight',{rotationY:-96,duration:.62},.18)
    .to('#world',{scale:1.76,duration:.63},.18)
    .to('#cloudNear',{x:-170,y:34,scale:1.25,duration:.83},.03)
    .to('#cloudMid',{x:155,y:-25,duration:.83},.03)
    .to('#cloudFar',{x:-65,y:22,duration:.83},.03)
    .to('#palace',{y:-12,duration:.83},.03)
    .to('#world',{scale:3.10,duration:.22},.78)
    .to('#doorLeft',{x:-85,autoAlpha:0,duration:.18},.82)
    .to('#doorRight',{x:85,autoAlpha:0,duration:.18},.82)
    .to('#gateFrame',{autoAlpha:0,duration:.18},.80)
    .to('#transition',{autoAlpha:1,duration:.18},.82);
}
