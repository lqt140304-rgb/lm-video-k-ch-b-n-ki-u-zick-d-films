import glob,os
from PIL import Image,ImageDraw,ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
LINES=[(1,53,'ĐÂY LÀ ĐIỀU XẢY RA KHI BẠN NUỐT KẸO CAO SU.'),(53,82,'BẠN LỠ NUỐT NÓ XUỐNG.'),(82,999,'KẸO ĐI QUA THỰC QUẢN VÀ RƠI VÀO DẠ DÀY.')]
HOOK='NUỐT KẸO CAO SU THÌ SAO?'
os.makedirs('fs',exist_ok=True)
def wrap(d,t,f,W):
    out=[];cur=''
    for w in t.split():
        x=(cur+' '+w).strip()
        if d.textlength(x,font=f)>W and cur:out.append(cur);cur=w
        else:cur=x
    return out+[cur]
def block(d,t,f,y,fill,W=920):
    for ln in wrap(d,t,f,W):
        w=d.textlength(ln,font=f);d.text(((1080-w)/2,y),ln,font=f,fill=fill,stroke_width=10,stroke_fill='black');y+=f.size*1.15
for p in sorted(glob.glob('fr/*.jpg')):
    n=int(os.path.basename(p)[:4]);im=Image.open(p).convert('RGB').resize((1080,1920),Image.LANCZOS);d=ImageDraw.Draw(im)
    if n<53:block(d,HOOK,ImageFont.truetype(FB,74),190,'#ffe14a')
    for a,b,t in LINES:
        if a<=n<b:block(d,t,ImageFont.truetype(FB,64),1330,'white')
    im.save('fs/%04d.jpg'%n,quality=93)
print('done')
