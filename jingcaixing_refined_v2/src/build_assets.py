from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import cv2, numpy as np, json, math, random
D=Path('/mnt/data/jingcaixing_refined_v2')
A=D/'assets'; A.mkdir(exist_ok=True)
orig=Image.open('/mnt/data/a_stylized_collage_poster_like_scene_in_the_same_a.png').convert('RGB')
clean=Image.open('/mnt/data/a_highly_detailed_digital_collage_ink_paper_styl.png').convert('RGB')
W,H=clean.size
orig.save(A/'original-reference.jpg',quality=92)
clean.save(A/'scene-unobstructed.webp',quality=95,method=6)
# Texture from original unoccluded paint, preserve rich print paper texture.
base=np.asarray(orig)
texture=base[485:610,360:470,:]
# masks palace; foreground will be over original clean image in preview, matte will allow future independent use.
pts=[(90,615),(125,598),(168,605),(210,592),(236,573),(257,557),(301,552),(332,559),
(367,579),(432,574),(460,582),(468,577),(495,555),(524,557),(545,541),(588,538),
(612,516),(619,506),(646,505),(666,495),(704,487),(733,474),(750,447),(762,441),
(817,449),(859,447),(883,454),(898,473),(950,488),(996,502),(1047,511),
(1073,521),(1092,542),(1110,546),(1157,577),(1187,571),(1242,573),
(1260,552),(1304,555),(1327,575),(1355,581),(1400,584),(1465,614),
(1510,633),(1600,655),(1671,662),(1671,790),(1300,790),(900,793),(400,793),(0,759),(0,634)]
# Mask includes side buildings and courtyard near base.
mask=Image.new('L',(W,H),0)
d=ImageDraw.Draw(mask); d.polygon(pts,fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(1.3))
arch=Image.new('RGBA',(W,H),(0,0,0,0)); arch.paste(clean,(0,0),mask)
arch.save(A/'palace-isolated.png',optimize=True)
# Construct camera sky+paper plate with building region removed. Extrapolate color via OpenCV Telea then smooth;
# artifact concealed by the isolated palace layer in the supplied composition.
arr=np.array(clean)
smask=np.asarray(mask)>5
inpaint_mask=(smask.astype('uint8')*255)
# crop to a more usable shape (sky color behind buildings, rather than inpaint giant plaza).
# Uses nearest sampled row from above palace and blends in broad sky/backdrop.
base_background=arr.copy().astype('float32')
for y in range(390,650):
 # Sky tonal field anchored at x, from the original unobstructed area immediately above roofs.
 sy=min(385,max(250,y-245))
 donor=arr[sy,:,:].astype('float32')
 # Gradual darkening down the canvas, with textured palette maintained
 shade=np.clip((y-390)/420,0,1)
 donor=donor*(1-0.17*shade)
 inds=smask[y]
 blend=(1.0 if y<=560 else max(0.0,min(1.0,(650.0-y)/90.0)))
 base_background[y,inds]=base_background[y,inds]*(1-blend)+donor[inds]*blend
# Because architecture remains full matte aligned, this transparent rebuild is only seen in parallax gaps.
Image.fromarray(np.clip(base_background,0,255).astype('uint8')).save(A/'scene-base-no-architecture.jpg',quality=93)
# Door rectification from original open panels, with conservative fill for areas outside red paint.
inputs=[('left','03_door_left.png',[[342,168],[556,332],[556,859],[318,859]]),
        ('right','04_door_right.png',[[1116,332],[1361,153],[1385,865],[1117,863]])]
for tag,imname,quad in inputs:
 image=cv2.imread(str(Path('/mnt/data/forbidden_city_relayered')/imname),cv2.IMREAD_UNCHANGED)
 iw,ih=400,760
 m=cv2.getPerspectiveTransform(np.float32(quad),np.float32([[0,0],[iw-1,0],[iw-1,ih-1],[0,ih-1]]))
 warped=cv2.warpPerspective(image,m,(iw,ih),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
 rgba=cv2.cvtColor(warped,cv2.COLOR_BGRA2RGBA)
 rr,gg,bb=rgba[:,:,0].astype('float32'),rgba[:,:,1].astype('float32'),rgba[:,:,2].astype('float32')
 # Preserve red lacquer, gold hardware, and cloud dot patterns. Screen away blue, beige border and alpha voids.
 paint=((rr>bb*1.35)&(rr>gg*.98)&(rr>65)&(rgba[:,:,3]>180))
 # Smooth mask to avoid hard artifacts and use red texture as background fill.
 a=cv2.GaussianBlur((paint*255).astype('uint8'),(5,5),1.2).astype('float32')/255
 a=np.clip((a-.10)/.82,0,1)[...,None]
 # Source authentic paint texture patch tiling mirrored for visual continuity
 tx=texture.astype('uint8')
 tiled=np.tile(tx,(math.ceil(ih/tx.shape[0])+1,math.ceil(iw/tx.shape[1])+1,1))[:ih,:iw]
 # slight vertical gradient (red oak shadow) and predictable noise
 yy=np.linspace(0,1,ih)[:,None,None]
 tint=(1.01-0.09*yy)
 fill=np.clip(tiled*tint,0,255).astype('float32')
 rgb=rgba[:,:,:3].astype('float32')*a+fill*(1-a)
 # Carefully bridge top corners and edges; avoid white paper fragments as part of door.
 rgb=np.uint8(np.clip(rgb,0,255))
 out=Image.fromarray(rgb,'RGB').convert('RGBA')
 # Cut-off highlight at very edges is masked by frame stroke
 draw=ImageDraw.Draw(out,'RGBA')
 draw.rectangle([4,4,395,755],outline=(229,167,77,200),width=3)
 draw.rectangle([11,10,389,750],outline=(82,19,15,100),width=2)
 out.save(A/f'door-{tag}-front.png')
 # Back face uses same historically textured red surface, softened; crossbars are vector in HTML.
 back=np.array(out.convert('RGB'),dtype='float32')
 back=back*.56+np.array([48,20,13])*.44
 Image.fromarray(np.uint8(np.clip(back,0,255))).save(A/f'door-{tag}-back.jpg',quality=92)
# one transparent cloud wave SVG each with precise editable circles
r=random.Random(41)
colors=['#E6BC78','#F1D5A5','#FFF1D9','#D39A50']
def cloud_svg(name,offset,amp,phase,count,alpha):
 circles=[]
 for j in range(count):
  t=j/(count-1)
  x=t*1672
  center=offset + 74*math.sin(t*math.pi*3+phase)+30*math.sin(t*math.pi*7+phase*.2)
  y=center + r.gauss(0,amp)
  # tapered cloud ribbon
  v=(1-abs(t-.5)*1.5)
  radius=(.60+r.random()*1.6)*max(.42,v)
  opacity=(.30+r.random()*.65)*v*alpha
  clr=r.choice(colors)
  circles.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius:.2f}" fill="{clr}" opacity="{opacity:.2f}"/>')
 content=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1672" height="941" viewBox="0 0 1672 941"><g id="{name}">'''+''.join(circles)+'</g></svg>'
 (A/f'{name}.svg').write_text(content,encoding='utf-8')
cloud_svg('cloud-near',745,28,1.5,2200,1)
cloud_svg('cloud-mid',445,14,.1,1100,.72)
cloud_svg('cloud-far',640,20,2.8,1350,.85)
# Gold ribbon separate native vector inspired by original image, no bitmap.
ribbon='''<svg xmlns="http://www.w3.org/2000/svg" width="1672" height="941" viewBox="0 0 1672 941">
<defs><linearGradient id="gold" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#F4D993"/><stop offset=".50" stop-color="#D6A34E"/><stop offset="1" stop-color="#FFF0B8"/></linearGradient></defs>
<path d="M1060 0 C1010 66 948 83 938 153 C926 225 1120 227 1022 318 S840 345 890 433" fill="none" stroke="url(#gold)" stroke-width="15" stroke-linecap="round" opacity=".86"/>
<path d="M1060 0 C1010 66 948 83 938 153 C926 225 1120 227 1022 318 S840 345 890 433" fill="none" stroke="#FFF3C7" stroke-width="1" opacity=".72"/></svg>'''
(A/'gold-ribbon.svg').write_text(ribbon,encoding='utf-8')
# A fully scalable gate jamb and upper beam for masking thin seams in 3D
frame='''<svg xmlns="http://www.w3.org/2000/svg" width="1672" height="941" viewBox="0 0 1672 941">
<defs><linearGradient id="col" x1="0" x2="1"><stop stop-color="#601915"/><stop offset=".45" stop-color="#a83b26"/><stop offset="1" stop-color="#5b1919"/></linearGradient><pattern id="brackets" width="34" height="24" patternUnits="userSpaceOnUse"><path d="M2 3 L8 20 H17 L24 3" fill="none" stroke="#D1A55C" stroke-width="2"/><circle cx="17" cy="10" r="2" fill="#FFF0BC"/></pattern></defs>
<path d="M451 145 Q836 110 1221 145 L1240 157 Q836 116 432 157Z" fill="#3a3430" stroke="#CF9C52" stroke-width="3"/>
<path d="M450 148 H1222 V192 H450Z" fill="#19364A" stroke="#D1A55C" stroke-width="4"/>
<rect x="458" y="155" width="756" height="26" fill="url(#brackets)"/>
<path d="M478 192 V895 H496 V192 M1176 192 V895 H1194 V192" fill="url(#col)" stroke="#D2A55E" stroke-width="3"/>
<path d="M466 885 H506 L506 897 H466Z M1167 885 H1205 V897 H1167Z" fill="#E1C3A1" stroke="#A97842" stroke-width="2"/>
</svg>'''
(A/'gate-frame.svg').write_text(frame,encoding='utf-8')
meta={'width':W,'height':H,'camera_center':{'x':836,'y':520},'doors':{'left':{'left':496,'top':192,'width':340,'height':696,'hinge':'left'},'right':{'left':836,'top':192,'width':340,'height':696,'hinge':'right'}},'layers':['scene-base-no-architecture.jpg','gold-ribbon.svg','palace-isolated.png','gate-frame.svg','door-left-front.png','door-right-front.png','cloud-far.svg','cloud-mid.svg','cloud-near.svg']}
(A/'layers.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print('wrote',len(list(A.iterdir())),'assets',W,H)
