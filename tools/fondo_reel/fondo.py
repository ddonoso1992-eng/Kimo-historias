from PIL import Image,ImageDraw,ImageFilter
import random
def fondo(w=1080,h=1920,b=30,seed=7):
    """Paisaje de bloques original: cielo, nubes cuadradas, montañas y pasto."""
    r=random.Random(seed); W,H=w//b,h//b; im=Image.new("RGB",(W,H)); p=im.load()
    for y in range(H):
        t=min(1,y/(H*.55)); c=[int(a+(q-a)*t) for a,q in zip((58,160,245),(190,235,255))]
        for x in range(W): p[x,y]=tuple(c)
    d=ImageDraw.Draw(im)
    d.rectangle([W-9,5,W-5,9],fill=(255,240,150)); d.rectangle([W-8,6,W-6,8],fill=(255,250,205))
    for cx,cy,l in [(2,6,9),(16,12,8),(4,18,7),(24,20,10)]:
        d.rectangle([cx,cy,cx+l,cy+1],fill=(255,255,255)); d.rectangle([cx+2,cy-1,cx+l-3,cy-1],fill=(255,255,255)); d.rectangle([cx+1,cy+2,cx+l-1,cy+2],fill=(220,240,252))
    def capa(y0,amp,top,cuerpo,var):
        y=y0
        for x in range(W):
            if x%3==0: y=max(y0-amp,min(y0+amp,y+r.choice([-2,-1,0,1,2])))
            for yy in range(y,H):
                c=top if yy<y+2 else cuerpo; v=r.randint(-var,var); p[x,yy]=tuple(max(0,min(255,q+v)) for q in c)
    capa(int(H*.36),4,(150,185,225),(130,165,210),5)
    capa(int(H*.43),4,(90,190,120),(75,165,105),7)
    capa(int(H*.52),2,(110,215,80),(95,190,70),9)
    im=im.resize((W*b,H*b),0).resize((w,h),0)
    return im
if __name__=="__main__": fondo().save("fondo.png")
