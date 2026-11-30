# موسيقى «أمابيانو» مولّدة لريل المجلة (112bpm): «لوغ درام» البيس المنزلق المميز، شيكر سريع، كلاب وريمشوت متأرجح، كورد بيانو جازي ناعم
# مؤثرات متزامنة: صوت قلب صفحة ورقية عند كل صفحة، و«بلوب» خشبي للأسطر، وختام بكورد مفتوح
# الاستخدام: python3 mus22.py events.json out.wav   (events من window.EVENTS في mag.html)
import sys, json, wave, numpy as np
SR=44100; rng=np.random.default_rng(181)
def env(n,a,r): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/r)
def mtof(m): return 440*2**((m-69)/12)
def lpf(x,c): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(f/c)**4); return np.fft.irfft(X,len(x))
def hpf(x,c): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1-1/(1+(f/c)**4); return np.fft.irfft(X,len(x))
def reverb(x,dec=1.6,mix=.2):
    n=int(dec*SR); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*5/dec); ir=lpf(ir,5500); ir/=np.sqrt((ir**2).sum())
    y=np.fft.irfft(np.fft.rfft(x,len(x)+n)*np.fft.rfft(ir,len(x)+n))[:len(x)]; return x*(1-mix)+y*mix*3
def add(b,x,t,g=1):
    i=int(t*SR)
    if i>=len(b) or i+len(x)<=0: return
    j=min(len(b),i+len(x)); b[max(0,i):j]+=x[max(0,-i):j-i]*g
def logdrum(m,d):  # بيس منزلق ببدء نغمي عالٍ يهبط
    n=int(d*SR); t=np.arange(n)/SR; f=mtof(m)*(1+1.2*np.exp(-t/.03)); x=np.sin(2*np.pi*np.cumsum(f)/SR)+.3*np.sin(2*np.pi*np.cumsum(f*2)/SR)*np.exp(-t/.05)
    return np.tanh(x*2.2)*np.minimum(1,t/.002)*np.exp(-t/(d*.6))*.55
def kick(): n=int(.3*SR); t=np.arange(n)/SR; return np.tanh(np.sin(2*np.pi*np.cumsum(50+100*np.exp(-t/.02))/SR)*np.exp(-t/.15)*1.6)*.8
def shaker(g=1): n=int(.06*SR); return hpf(rng.standard_normal(n),6500)*env(n,.008,.018)*.22*g
def clap():
    n=int(.25*SR); x=rng.standard_normal(n); e=np.zeros(n)
    for d in (0,.01,.02): e+=env(n,.0005,.008)*(np.arange(n)>=d*SR)
    e+=env(n,.001,.09)*.6; return hpf(lpf(x*e,8000),1000)*.5
def rim(): n=int(.08*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*1650*t)*.6+hpf(rng.standard_normal(n),2500)*.4)*np.exp(-t/.012)*.4
def piano(ms,d):
    n=int(d*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for m in ms: f=mtof(m); x+=(np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2*f*t)*np.exp(-t/.4))*np.exp(-t/1.2)
    return lpf(x/len(ms),3200)*np.minimum(1,t/.004)*.24
def pageflip(d=.5):
    n=int(d*SR); t=np.arange(n)/SR; x=rng.standard_normal(n); y=np.zeros(n)
    for i in range(0,n,512): y[i:i+512]=x[i:i+512]*rng.uniform(.3,1)
    return hpf(lpf(y,6000),800)*np.sin(np.pi*t/d)**1.5*.45
def build(E):
    bpm=E["bpm"]; b=60/bpm; T=E["total"]; N=int((T+.4)*SR)
    D=np.zeros(N); M=np.zeros(N); FX=np.zeros(N)
    lg=E["logo"]
    prog=[(50,[62,65,69,72]),(43,[59,62,65,69]),(48,[60,64,67,71]),(45,[60,64,67,69])]  # Dm9 G7 Cmaj7 Am7
    # نمط لوغ درام بالسدس عشر
    logpat=[(0,0),(3,0),(6,7),(10,0),(11,5),(14,3)]
    nbar=int(T/(4*b))+1
    for B4 in range(nbar):
        t0=B4*4*b; root,ch=prog[B4%4]
        if t0>=lg+4*b: break
        add(M,piano([m+12 for m in ch],2*b),t0,1); add(M,piano([m+12 for m in ch],1.5*b),t0+2.5*b,.7)
        for k in range(16):
            t=t0+k*b/4
            add(D,shaker(1 if k%2 else .6),t,1)
            if k%4==0: add(D,kick(),t,1)
            if k in (4,12): add(D,clap(),t,.9)
            if k in (7,10,15): add(D,rim(),t,.8)
        for s,iv in logpat: add(M,logdrum(root-24+iv,b*.6),t0+s*b/4,1)
    for f in E["flips"]: add(FX,pageflip(),f-.05,1)
    add(M,piano([62,65,69,72,76],3),lg,1.3)
    x=D*.85+reverb(M,1.4,.18)*.95+FX
    fo=int(1.8*SR); x=x[:int(T*SR)]; x[-fo:]*=np.linspace(1,0,fo)
    x=np.tanh(x*1.1); return x/np.max(np.abs(x))*.6
if __name__=="__main__":
    E=json.load(open(sys.argv[1])); x=build(E)
    st=np.stack([x,np.roll(x,int(.011*SR))*.96],1)
    w=wave.open(sys.argv[2],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close(); print("ok")
