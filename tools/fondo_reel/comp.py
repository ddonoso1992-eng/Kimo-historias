import numpy as np,glob,os,sys,json,subprocess
from PIL import Image,ImageFilter
from fondo import fondo
P=json.load(open('/tmp/c/plan.json'))
# lo/hi: umbral de distancia (normalizada) para la mesa; ob: umbral para objetos que sobresalen; eps: cuanto sobresalen
CFG=json.load(open('cfg.json'))
BG=np.asarray(fondo().filter(ImageFilter.GaussianBlur(5)),np.float32)
def plano(n):
    h,w=n.shape; Y,X=np.mgrid[0:h:6,0:w:6]; Y=Y.ravel()/h;X=X.ravel()/w; Z=n[::6,::6].ravel(); k=(Y>.35)&(Z>.12); A=np.c_[X[k],Y[k],np.ones(k.sum())];z=Z[k]
    r=np.random.default_rng(0);b=None;bi=-1
    for _ in range(250):
        i=r.choice(len(z),3,replace=False)
        try:c=np.linalg.solve(A[i],z[i])
        except Exception:continue
        if c[1]<.3:continue
        e=z-A@c; s=(abs(e)<.012).sum()
        if s>bi:bi=s;b=c
    if b is None:return None
    q=abs(z-A@b)<.015; return np.linalg.lstsq(A[q],z[q],rcond=None)[0]
def mascara(d,c,size):
    d=d.astype(np.float32); lo,hi=np.percentile(d,1),np.percentile(d,99.5); n=(d-lo)/(hi-lo)
    m=np.clip((n-c['lo'])/c.get('r',.08),0,1)
    if c.get('pl'):
        a=plano(n); h,w=n.shape;Y,X=np.mgrid[0:h,0:w]; res=n-(a[0]*X/w+a[1]*Y/h+a[2]); e=c.get('eps',.009)
        m=np.clip((res-e)/.007,0,1)*np.clip((n-c['pl'])/.04,0,1)
    elif c.get('ob') is not None:
        a=plano(n)
        if a is not None:
            h,w=n.shape;Y,X=np.mgrid[0:h,0:w]; res=n-(a[0]*X/w+a[1]*Y/h+a[2])
            o=np.clip((res-c.get('eps',.03))/.03,0,1)*np.clip((n-c['ob'])/.04,0,1); m=np.maximum(m,o)
    for x0,y0,x1,y1 in c.get('quita',[]): m[int(y0*518):int(y1*518),int(x0*518):int(x1*518)]=0
    for x0,y0,x1,y1,t in c.get('zona',[]):
        a=(slice(int(y0*518),int(y1*518)),slice(int(x0*518),int(x1*518))); m[a]*=np.clip((n[a]-t)/.06,0,1)
    from scipy.ndimage import label
    l,q=label(m>.15); a=np.bincount(l.ravel()); a[0]=10**9; m=m*(a[l]>c.get('min',.012)*m.size)
    return m
def compon(im,m,t):
    z,cx,cy=t.get('zoom',1),t.get('cx',.5),t.get('cy',.5);w,h=im.size;cw,ch=w/z,h/z;x,y=(w-cw)*cx,(h-ch)*cy
    # relleno 9:16
    r=max(1080/cw,1920/ch);W,H=1080/r,1920/r;x+=(cw-W)/2;y+=(ch-H)/2;b=(x,y,x+W,y+H)
    f=np.asarray(im.resize((1080,1920),Image.LANCZOS,box=b),np.float32)
    M=Image.fromarray((m*255).astype(np.uint8)).resize((478,850),Image.BICUBIC).filter(ImageFilter.MinFilter(3)).resize(im.size,Image.BICUBIC).resize((1080,1920),Image.BICUBIC,box=b).filter(ImageFilter.GaussianBlur(2))
    S=Image.fromarray(np.pad(np.asarray(M.resize((270,480))),((6,0),(0,0)))[:480]).filter(ImageFilter.GaussianBlur(9)).resize((1080,1920)); S=np.asarray(S,np.float32)[...,None]/255
    M=np.asarray(M,np.float32)[...,None]/255; B=BG*(1-.45*S)
    return Image.fromarray((f*M+B*(1-M)).clip(0,255).astype(np.uint8))
def cuadro(s,k,ema=None):
    i,j=map(int,s.split('_')); f=f'f/{s}/{k:04d}.png'; c=CFG[s]
    h=f'hd/{s}/{k:04d}.jpg'; im=Image.open(h if os.path.exists(h) else f).convert('RGB'); m=mascara(np.load(f[:-3]+'npy'),c,im.size)
    if c.get('azul'):
        a=np.asarray(im.resize((518,518)),np.float32); fr=(a[...,2]>a[...,0]+4)|(a.min(-1)>150)
        fr=np.asarray(Image.fromarray((fr*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)))>0
        for x0,y0,x1,y1 in c['azul']:
            w=(slice(int(y0*518),int(y1*518)),slice(int(x0*518),int(x1*518))); m[w]*=~fr[w]
    if c.get('claro'):
        L=np.asarray(im.convert('L').resize((518,518)).filter(ImageFilter.GaussianBlur(4)),np.float32)
        for x0,y0,x1,y1,t in c['claro']:
            w=(slice(int(y0*518),int(y1*518)),slice(int(x0*518),int(x1*518))); m[w]*=np.clip((t-L[w])/10,0,1)
    if c.get('claro') or c.get('azul'):
        from scipy.ndimage import label
        l,_=label(m>.15); a=np.bincount(l.ravel()); a[0]=10**9; m=m*(a[l]>.012*m.size)
    if ema is not None and c.get('ema',.5): m=m*(1-c.get('ema',.5))+ema*c.get('ema',.5)
    return compon(im,m,P['frases'][i]['tomas'][j]),m
if __name__=="__main__":
    if sys.argv[1]=='ver':
        L=[(s,k) for s in CFG for k in sorted(set(np.linspace(1,len(glob.glob(f'f/{s}/*.png')),3).astype(int)))]
        L=[x for x in L if os.path.exists(f'f/{x[0]}/{x[1]:04d}.npy')]
        W=Image.new('RGB',(220*12,391*((len(L)+11)//12)))
        for q,(s,k) in enumerate(L): W.paste(cuadro(s,k)[0].resize((220,391)),(q%12*220,q//12*391))
        W.save('ver.jpg'); print(L)
    else:
        for s in sys.argv[1:]:
            n=len(glob.glob(f'f/{s}/*.png')); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p',f'out/{s}.mp4'],stdin=subprocess.PIPE); e=None
            for k in range(1,n+1): a,e=cuadro(s,k,e); p.stdin.write(a.tobytes())
            p.stdin.close();p.wait();print(s,n,flush=True)
