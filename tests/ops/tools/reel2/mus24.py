# موسيقى «باروك» مولّدة لريل الريزو (104bpm): هاربسيكورد بأربيجات سادس عشر متواصلة (نمط ألبرتي/باخ)، باص متصل بالثُمن،
# وتشيلو ناعم، مع إيقاع خفيف (شيكر + كيك ناعم) ليبقى حديثاً. مؤثرات: نقرة الزر، «تِك» ورقي لكل صف ينقلب، انزلاق الشاشة، وختام بكورد مفتوح
# الاستخدام: python3 mus24.py events.json out.wav   (events من window.EVENTS في riso.html)
import sys, json, wave, numpy as np
SR=44100; rng=np.random.default_rng(241)
def env(n,a,r): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/r)
def mtof(m): return 440*2**((m-69)/12)
def lpf(x,c): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(f/c)**4); return np.fft.irfft(X,len(x))
def hpf(x,c): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1-1/(1+(f/c)**4); return np.fft.irfft(X,len(x))
def reverb(x,dec=1.8,mix=.22):
    n=int(dec*SR); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*5/dec); ir=lpf(ir,5000); ir/=np.sqrt((ir**2).sum())
    y=np.fft.irfft(np.fft.rfft(x,len(x)+n)*np.fft.rfft(ir,len(x)+n))[:len(x)]; return x*(1-mix)+y*mix*3
def add(b,x,t,g=1):
    i=int(t*SR)
    if i>=len(b) or i+len(x)<=0: return
    j=min(len(b),i+len(x)); b[max(0,i):j]+=x[max(0,-i):j-i]*g
HC={}
def harp(m,d=.5):  # هاربسيكورد: نبرة غنية بالتوافقيات مع «نتفة» حادة
    k=(m,d)
    if k in HC: return HC[k]
    n=int(d*SR); t=np.arange(n)/SR; f=mtof(m); x=np.zeros(n)
    for h in range(1,12): x+=np.sin(2*np.pi*f*h*t+h)*(1/h**.7)*np.exp(-t*(1.5+h*.9))
    x+=hpf(rng.standard_normal(n),3000)*np.exp(-t/.004)*.4
    HC[k]=x*np.minimum(1,t/.001)*.12; return HC[k]
def cello(m,d):
    n=int(d*SR); t=np.arange(n)/SR; f=mtof(m)*(1+.004*np.sin(2*np.pi*5*t)); ph=2*np.pi*np.cumsum(f)/SR
    x=sum(np.sin(h*ph)/h for h in range(1,7)); return lpf(x,1400)*np.minimum(1,t/.15)*np.minimum(1,(d-t)/.2+.0)*.16
def kick(): n=int(.25*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(50+80*np.exp(-t/.02))/SR)*np.exp(-t/.12)*.6
def shaker(g=1): n=int(.05*SR); return hpf(rng.standard_normal(n),7000)*env(n,.006,.014)*.16*g
def tick(): n=int(.07*SR); t=np.arange(n)/SR; return (hpf(rng.standard_normal(n),2500)*.6+np.sin(2*np.pi*2200*t)*.4)*np.exp(-t/.01)*.35
def click(): n=int(.08*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*1100*t)*np.exp(-t/.012)*.55
def swish(): n=int(.45*SR); t=np.arange(n)/SR; return hpf(lpf(rng.standard_normal(n),5000),700)*np.sin(np.pi*t/t[-1])**2*.35
def build(E):
    bpm=E["bpm"]; b=60/bpm; T=E["total"]; N=int((T+.5)*SR)
    D=np.zeros(N); M=np.zeros(N); FX=np.zeros(N); lg=E["logo"]; ph=E["title"]
    # تسلسل باروكي: Dm Gm C F Bb Gdim/E A7 Dm (دائرة الخامسات)
    prog=[(50,[62,65,69]),(43,[62,67,70]),(48,[64,67,72]),(41,[65,69,72]),(46,[62,65,70]),(40,[64,67,70]),(45,[61,64,67]),(50,[62,65,69])]
    nbar=int(T/(4*b))+1
    for B4 in range(nbar):
        t0=B4*4*b
        if t0>=lg: break
        for half in range(2):
            root,ch=prog[(B4*2+half)%8]; th=t0+half*2*b
            pat=[ch[0],ch[1],ch[2],ch[1]+12,ch[2],ch[1],ch[0]+12,ch[1]]  # أربيج بالسادس عشر
            for k in range(8): add(M,harp(pat[k]+(12 if t0>=ph else 0) if B4>=1 else pat[k]),th+k*b/4,1)
            if t0>=ph:
                for k in range(4): add(M,harp(root-12+(7 if k%2 else 0),.6),th+k*b/2,1.1)
                add(M,cello(root,2*b*.98),th,1)
        if t0>=ph:
            for k in range(16):
                add(D,shaker(1 if k%2 else .5),t0+k*b/4,1)
            for k in (0,2): add(D,kick(),t0+k*b,1)
    for t in E["taps"]: add(FX,click(),t,1)
    for t in E["rowflips"]: add(FX,tick(),t,1)
    add(FX,swish(),E["screen"],1); add(FX,swish(),E["guide"],.9)
    for i,m in enumerate([50,57,62,65,69,74]): add(M,harp(m,3),lg+i*.06,1.5)
    x=D*.8+reverb(M,1.6,.2)*1.0+FX
    fo=int(1.8*SR); x=x[:int(T*SR)]; x[-fo:]*=np.linspace(1,0,fo)
    x=np.tanh(x*1.1); return x/np.max(np.abs(x))*.6
if __name__=="__main__":
    E=json.load(open(sys.argv[1])); x=build(E)
    st=np.stack([x,np.roll(x,int(.011*SR))*.96],1)
    w=wave.open(sys.argv[2],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close(); print("ok")
