# Portada y header de BL1 Menu Music (imágenes del usuario: logo BL1, logo BL2, Claptrap).
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageChops
F="/usr/share/fonts/redhat/RedHatDisplay-Black.otf"; FB="/usr/share/fonts/redhat/RedHatDisplay-Bold.otf"
FN="/usr/share/fonts/urw-base35/NimbusRoman-Bold.otf"
OSC=(40,16,4)
random.seed(7)

def fondo(W,H,sol):
    # cielo de atardecer en Pandora: café oscuro arriba -> naranja quemado -> arena
    g=Image.new("RGB",(1,H))
    for y in range(H):
        t=y/H
        if t<0.55: a,b,u=(52,24,10),(196,92,30),t/0.55
        else: a,b,u=(196,92,30),(236,168,86),(t-0.55)/0.45
        g.putpixel((0,y),tuple(int(a[i]+(b[i]-a[i])*u) for i in range(3)))
    f=g.resize((W,H)).convert("RGBA")
    # sol con halo
    sx,sy,sr=sol
    halo=Image.new("L",(W,H)); ImageDraw.Draw(halo).ellipse([sx-sr*2.6,sy-sr*2.6,sx+sr*2.6,sy+sr*2.6],fill=200)
    halo=halo.filter(ImageFilter.GaussianBlur(sr*0.9))
    f.alpha_composite(Image.merge("RGBA",(*Image.new("RGB",(W,H),(255,200,110)).split(),halo)))
    disco=Image.new("L",(W,H)); ImageDraw.Draw(disco).ellipse([sx-sr,sy-sr,sx+sr,sy+sr],fill=235); disco=disco.filter(ImageFilter.GaussianBlur(3))
    f.alpha_composite(Image.merge("RGBA",(*Image.new("RGB",(W,H),(255,226,150)).split(),disco)))
    # mesetas (siluetas) en dos capas
    for capa,(col,base,alto) in enumerate((((120,52,22),0.80,0.16),((62,26,10),0.88,0.12))):
        pts=[(0,H)]; x=0
        while x<W+80:
            if random.random()<0.25:  # meseta plana
                h=H*(base-alto*random.uniform(0.6,1)); w=random.randint(int(W*0.08),int(W*0.16))
                pts+= [(x,h),(x+w,h)]; x+=w
            else:
                pts.append((x,H*(base-alto*random.uniform(0,0.35)))); x+=random.randint(int(W*0.03),int(W*0.07))
        pts.append((W,H)); m=Image.new("L",(W,H)); ImageDraw.Draw(m).polygon(pts,fill=255)
        f.alpha_composite(Image.merge("RGBA",(*Image.new("RGB",(W,H),col).split(),m)))
    # polvo y viñeta
    r=Image.effect_noise((W,H),30).filter(ImageFilter.GaussianBlur(0.7))
    f=Image.blend(f.convert("RGB"),Image.merge("RGB",(r,r.point(lambda v:v*0.75),r.point(lambda v:v*0.5))),0.08).convert("RGBA")
    vig=Image.new("L",(W,H)); b=int(min(W,H)*0.16); ImageDraw.Draw(vig).rectangle([0,0,W,H],outline=255,width=b)
    vig=vig.filter(ImageFilter.GaussianBlur(b*0.9)).point(lambda v:int(v*0.85))
    f.alpha_composite(Image.merge("RGBA",(*Image.new("RGB",(W,H),(30,12,3)).split(),vig)))
    return f

def logo(path,ancho):
    l=Image.open(path).convert("RGBA"); l=l.crop(l.split()[3].getbbox())
    return l.resize((ancho,int(l.height*ancho/l.width)),Image.LANCZOS)

def con_brillo(f,img,xy,radio,col=(255,205,90),fuerza=0.75):
    W,H=f.size; a=Image.new("L",(W,H)); a.paste(img.split()[3],xy)
    a=a.filter(ImageFilter.GaussianBlur(radio)).point(lambda v:int(v*fuerza))
    f.alpha_composite(Image.merge("RGBA",(*Image.new("RGB",(W,H),col).split(),a)))
    c=Image.new("RGBA",(W,H),(0,0,0,0)); c.paste(img,xy,img); f.alpha_composite(c)

def sombra(f,img,xy,off,radio):
    W,H=f.size; a=Image.new("L",(W,H)); a.paste(img.split()[3],(xy[0]+off[0],xy[1]+off[1]))
    a=a.filter(ImageFilter.GaussianBlur(radio)).point(lambda v:int(v*0.6))
    f.alpha_composite(Image.merge("RGBA",(*Image.new("RGB",(W,H),(25,8,0)).split(),a)))

def texto(d,xy,s,fo,col,o=6,borde=5):
    d.text((xy[0]+o,xy[1]+o),s,font=fo,fill=OSC); d.text(xy,s,font=fo,fill=col,stroke_width=borde,stroke_fill=OSC)

def notas(f,zona,n,tam):
    x0,y0,x1,y1=zona; capa=Image.new("RGBA",f.size,(0,0,0,0)); d=ImageDraw.Draw(capa)
    for i in range(n):
        s=random.choice("♪♫♩♬"); t=int(tam*random.uniform(0.55,1.15)); fo=ImageFont.truetype(FN,t)
        x=random.randint(x0,x1); y=random.randint(y0,y1); a=random.randint(150,235)
        g=Image.new("RGBA",(t*2,t*2),(0,0,0,0)); ImageDraw.Draw(g).text((t//3,t//4),s,font=fo,fill=(255,222,120,a),stroke_width=max(2,t//22),stroke_fill=(70,30,5,a))
        g=g.rotate(random.uniform(-22,22),resample=Image.BICUBIC); capa.alpha_composite(g,(x,y))
    br=capa.split()[3].filter(ImageFilter.GaussianBlur(tam*0.18)).point(lambda v:int(v*0.6))
    f.alpha_composite(Image.merge("RGBA",(*Image.new("RGB",f.size,(255,200,90)).split(),br))); f.alpha_composite(capa)

def ecualizador(f,x0,y0,ancho,alto,barras):
    d=ImageDraw.Draw(f); w=ancho/barras
    for i in range(barras):
        h=alto*(0.45+0.55*abs(math.sin(i*0.55+0.4)))
        x=x0+i*w; d.rounded_rectangle([x+w*0.18,y0-h,x+w*0.82,y0],radius=int(w*0.25),fill=(255,214,110,230),outline=OSC,width=3)

def claptrap(alto):
    c=Image.open("Claptrap_Borderlands.webp").convert("RGBA"); c=c.crop(c.split()[3].getbbox())
    c=c.resize((int(c.width*alto/c.height),alto),Image.LANCZOS)
    return ImageEnhance.Sharpness(c).enhance(1.6)

# ---------------- portada 1920x1080
W,H=1920,1080
f=fondo(W,H,(1480,560,190))
cl=claptrap(880); cx,cy=W-cl.width-150,H-cl.height-60
notas(f,(1080,60,1830,620),11,120)
sombra(f,cl,(cx,cy),(26,18),18); con_brillo(f,cl,(cx,cy),28,(255,190,90),0.5)
bl1=logo("logo-bl1.png",1180); con_brillo(f,bl1,(70,40),40)
d=ImageDraw.Draw(f)
texto(d,(96,430),"MENU",ImageFont.truetype(F,170),(255,226,160),8,6)
texto(d,(96,600),"MUSIC",ImageFont.truetype(F,170),(255,250,240),8,6)
fo=ImageFont.truetype(FB,46); texto(d,(104,800),"for",fo,(255,232,195),4,4)
bl2=logo("logo-borderlands-2.webp",330); con_brillo(f,bl2,(185,792),14,(255,205,90),0.6)
fo=ImageFont.truetype(FB,38)
for i,s in enumerate(("La música del menú de Borderlands 1","Nunca suenan las dos a la vez")):
    y=900+i*56; d.ellipse([106,y+15,124,y+33],fill=(255,226,160),outline=OSC,width=3); texto(d,(144,y),s,fo,(255,250,240),4,4)
ecualizador(f,cx-40,H-38,cl.width+120,70,22)
f.convert("RGB").save("portada-final.png")

# ---------------- header 1300x372
random.seed(3)
W,H=1300,372
f=fondo(W,H,(1050,190,80))
cl=claptrap(352); cx,cy=W-cl.width-70,H-cl.height-6
notas(f,(700,20,900,180),6,58)
sombra(f,cl,(cx,cy),(12,8),9); con_brillo(f,cl,(cx,cy),14,(255,190,90),0.5)
bl1=logo("logo-bl1.png",470); con_brillo(f,bl1,(34,18),18)
d=ImageDraw.Draw(f); fo=ImageFont.truetype(F,96); an=d.textlength("MENU ",font=fo)
texto(d,(48,150),"MENU",fo,(255,226,160),5,4); texto(d,(48+an,150),"MUSIC",fo,(255,250,240),5,4)
texto(d,(52,272),"The classic Borderlands 1 menu theme in",ImageFont.truetype(FB,30),(255,240,215),3,3)
bl2=logo("logo-borderlands-2.webp",165); con_brillo(f,bl2,(52+int(d.textlength("The classic Borderlands 1 menu theme in ",font=ImageFont.truetype(FB,30))),266),8,(255,205,90),0.6)
f.convert("RGB").save("header-1300x372.png")
