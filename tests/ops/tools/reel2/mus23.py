# موسيقى «بوب روك» مولّدة لريل خريطة المدينة (128bpm): غيتار كهربائي بكوردات قوية مشوّهة بنمط ثُماني، بيس ثُماني، طبول روك (كيك/سنير/كراش)، ولحن غيتار نظيف
# مؤثرات متزامنة: «بوب» لسقوط كل دبوس، نقر لوحة مفاتيح للبحث، «ووش» عند التصفية، رنّة عند ظهور العيادة، نقرة الحجز، وطقة المفتاح
# الاستخدام: python3 mus23.py events.json out.wav   (events من window.EVENTS في map.html)
import sys, json, wave, numpy as np
SR=44100; rng=np.random.default_rng(191)
def env(n,a,r): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/r)
def mtof(m): return 440*2**((m-69)/12)
def lpf(x,c): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(f/c)**4); return np.fft.irfft(X,len(x))
def hpf(x,c): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1-1/(1+(f/c)**4); return np.fft.irfft(X,len(x))
def reverb(x,dec=1.2,mix=.15):
    n=int(dec*SR); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*5/dec); ir=lpf(ir,6000); ir/=np.sqrt((ir**2).sum())
    y=np.fft.irfft(np.fft.rfft(x,len(x)+n)*np.fft.rfft(ir,len(x)+n))[:len(x)]; return x*(1-mix)+y*mix*3
def add(b,x,t,g=1):
    i=int(t*SR)
    if i>=len(b) or i+len(x)<=0: return
    j=min(len(b),i+len(x)); b[max(0,i):j]+=x[max(0,-i):j-i]*g
def saw(f,n): t=np.arange(n)/SR; return 2*((f*t)%1)-1
def power(root,d,mute=False):  # كورد قوة (الأساس + الخامسة + الأوكتاف) مشوّه
    n=int(d*SR); x=sum(saw(mtof(m)*(1+dt),n) for m in (root,root+7,root+12) for dt in (-.003,.003))/6
    x=np.tanh(x*6)*.5; x=lpf(hpf(x,90),3200 if not mute else 1500)
    return x*np.minimum(1,np.arange(n)/SR/.004)*np.exp(-np.arange(n)/SR/(.06 if mute else d*.8))*.35
def clean(m,d):
    n=int(d*SR); f=mtof(m); p=max(2,int(SR/f)); buf=lpf(np.tile(rng.uniform(-1,1,p),4),4000)[:p]; out=np.zeros(n)
    for i in range(n): out[i]=buf[i%p]; buf[i%p]=.5*(buf[i%p]+buf[(i+1)%p])*.996
    return out*.3
def bass(m,d): n=int(d*SR); t=np.arange(n)/SR; return lpf(saw(mtof(m),n),600)*env(n,.003,d*.7)*.5
def kick(): n=int(.3*SR); t=np.arange(n)/SR; return np.tanh(np.sin(2*np.pi*np.cumsum(55+110*np.exp(-t/.02))/SR)*np.exp(-t/.14)*1.8)*.85
def snare():
    n=int(.3*SR); t=np.arange(n)/SR; x=hpf(lpf(rng.standard_normal(n),9000),900)*np.exp(-t/.11)+np.sin(2*np.pi*190*t)*np.exp(-t/.05)*.7
    return x*.8
def hat(): n=int(.05*SR); return hpf(rng.standard_normal(n),8500)*env(n,.0004,.015)*.25
def crash(): n=int(1.6*SR); t=np.arange(n)/SR; return hpf(rng.standard_normal(n),4000)*np.exp(-t/.6)*.3
def pop(): n=int(.12*SR); t=np.arange(n)/SR; f=400+900*np.exp(-t/.02); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.04)*.3
def key(): n=int(.05*SR); return hpf(rng.standard_normal(n),1800)*np.exp(-np.arange(n)/SR/.008)*.35
def whoosh(): n=int(.5*SR); t=np.arange(n)/SR; x=hpf(lpf(rng.standard_normal(n),6000),600)*np.sin(np.pi*t/t[-1])**2; return x*.4
def ding(): n=int(1.2*SR); t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*t)*np.exp(-t/dd) for f,dd in ((1318,.5),(1760,.4)))*.2
def click(): n=int(.06*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*1500*t)*np.exp(-t/.008)*.5
def build(E):
    bpm=E["bpm"]; b=60/bpm; T=E["total"]; N=int((T+.4)*SR)
    D=np.zeros(N); M=np.zeros(N); FX=np.zeros(N)
    mp,filt,mine,lg=E["map"],E["filter"],E["mine"],E["logo"]
    prog=[40,47,49,45]  # E B C# A (I V vi IV)
    nbar=int(T/(4*b))+1
    for B4 in range(nbar):
        t0=B4*4*b; root=prog[B4%4]
        if t0>=lg+4*b: break
        full=t0>=filt
        for k in range(8):
            t=t0+k*b/2
            if t0>=mp: add(M,power(root,b/2*.95,mute=not full),t,1 if full else .7)
            if t0>=mp: add(M,bass(root-12,b/2*.9),t,1)
            add(D,hat(),t,.8 if t0>=mp else .4)
        if t0>=mp:
            for k in range(4):
                if k in (0,2): add(D,kick(),t0+k*b,1)
                if k in (1,3): add(D,snare(),t0+k*b,1 if full else .6)
            if full: add(D,kick(),t0+2.5*b,.7)
        if full and B4%2==0:
            for i,m in enumerate([64,68,71,73,71,68]): add(M,clean(m+12,b*.8),t0+i*b*.66,.8)
    add(D,crash(),filt,1); add(D,crash(),mine,.8)
    for t in E["drops"]: add(FX,pop(),t+.1,1)
    for k in range(int(1.2*14)): add(FX,key(),E["type"]+k/14,.8)
    for k in range(int(.8*14)): add(FX,key(),E["type"]+1.2+k/14,.8)
    add(FX,whoosh(),filt,1); add(FX,ding(),mine+.3,1); add(FX,click(),E["book"],1)
    add(FX,click(),E["toggle"]+1.2*b,1); add(D,crash(),lg,1); add(M,power(40,2.5),lg,1.3)
    x=D*.85+reverb(M,1.0,.12)*.9+FX
    fo=int(1.8*SR); x=x[:int(T*SR)]; x[-fo:]*=np.linspace(1,0,fo)
    x=np.tanh(x*1.1); return x/np.max(np.abs(x))*.6
if __name__=="__main__":
    E=json.load(open(sys.argv[1])); x=build(E)
    st=np.stack([x,np.roll(x,int(.011*SR))*.96],1)
    w=wave.open(sys.argv[2],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close(); print("ok")
