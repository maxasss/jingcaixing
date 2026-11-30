from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import cv2, numpy as np, math,io,cairosvg
P=Path('/mnt/data/jingcaixing_refined_v2'); A=P/'assets'; D=P/'previews'
W,H=1672,941
base=Image.open(A/'scene-base-no-architecture.jpg').convert('RGBA');palace=Image.open(A/'palace-isolated.png').convert('RGBA')
def svg(s):return Image.open(io.BytesIO(cairosvg.svg2png(url=str(A/s),output_width=W,output_height=H))).convert('RGBA')
cf,cm,cn,ribbon,frame=[svg(s) for s in ['cloud-far.svg','cloud-mid.svg','cloud-near.svg','gold-ribbon.svg','gate-frame.svg']]
doors=[Image.open(A/f'door-{lr}-front.png').convert('RGBA') for lr in ['left','right']]

def project(u,v,hinge,ang,right=False):
 dx=u-340 if right else u
 x=hinge + dx*math.cos(ang)
 z=-dx*math.sin(-ang if right else ang)
 F=1600; S=F/(F-z)
 return 836+(x-836)*S,520+(v+192-520)*S

def add_door(canvas,door,tag,ang):
 right=tag=='right';hinge=1176 if right else 496
 uv=[(0,0),(340,0),(340,696),(0,696)]
 if not right:
  quad=[project(u,v,hinge,ang,right) for u,v in uv]
 else:
  quad=[project(u,v,hinge,ang,right) for u,v in uv]
 src=np.float32([[0,0],[door.width-1,0],[door.width-1,door.height-1],[0,door.height-1]])
 dst=np.float32(quad)
 trans=cv2.getPerspectiveTransform(src,dst)
 rgba=cv2.warpPerspective(np.asarray(door),trans,(W,H),borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0),flags=cv2.INTER_LINEAR)
 canvas.alpha_composite(Image.fromarray(rgba))

def shift(img,dx,dy):
 result=Image.new('RGBA',(W,H));result.paste(img,(round(dx),round(dy)));return result

def make_frame(p):
 t=lambda a,b:max(0,min(1,(p-a)/(b-a)))
 smooth=lambda z:z*z*(3-2*z)
 bg=base.copy();bg.alpha_composite(shift(cf,-p*65,p*22));bg.alpha_composite(shift(palace,0,-p*12));bg.alpha_composite(ribbon)
 bg.alpha_composite(shift(cm,p*155,-p*26))
 angle=math.radians(96*smooth(t(.15,.78)))
 add_door(bg,doors[0],'left',angle);add_door(bg,doors[1],'right',angle)
 if p<.85: bg.alpha_composite(frame)
 bg.alpha_composite(shift(cn,-p*170,p*36))
 focus=smooth(t(.06,.83));pas=smooth(t(.76,1));s=1+focus*.76+pas*1.35
 crop_w=W/s;crop_h=H/s;cx,cy=836,520
 bounds=(int(cx-crop_w/2),int(cy-crop_h/2),int(cx+crop_w/2),int(cy+crop_h/2))
 bounds=(max(0,bounds[0]),max(0,bounds[1]),min(W,bounds[2]),min(H,bounds[3]))
 img=bg.crop(bounds).resize((W,H),Image.Resampling.LANCZOS)
 # Final content fade over first hero stage only for end. 
 if p>.90:
  overlay=Image.new('RGBA',(W,H),'#F1E9DA');overlay.putalpha(int(245*smooth(t(.9,1))))
  img.alpha_composite(overlay)
 img.convert('RGB').save(D/f'storyboard_{round(p*100):03}.jpg',quality=88,optimize=True)
for p in [0,.20,.45,.70,.88,1]:make_frame(p)
# Contact sheet two rows of 3
thumbsize=(580,327);sheet=Image.new('RGB',(3*thumbsize[0]+80,2*(thumbsize[1]+45)+36),'#f4e8d7');d=ImageDraw.Draw(sheet)
for i,p in enumerate([0,.20,.45,.70,.88,1]):
 im=Image.open(D/f'storyboard_{round(p*100):03}.jpg').resize(thumbsize,Image.Resampling.LANCZOS)
 x=20+i%3*(thumbsize[0]+20);y=20+i//3*(thumbsize[1]+45)
 sheet.paste(im,(x,y));d.text((x+12,y+thumbsize[1]+9),f'{round(p*100):03}%    scroll to open / move through the gate',fill='#7d3225')
sheet.save(D/'storyboard_contact.jpg',quality=88)
print('previews ready')
