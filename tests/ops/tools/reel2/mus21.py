# موسيقى «فالس سيليستا» مولّدة لريل سماء النجوم (150bpm بميزان 3/4): بيس على الضربة الأولى وكوردان على 2 و3، سيليستا للّحن، أربيجيو هارب، وتريات ناعمة
# مؤثرات متزامنة: «تينغ» صاعد لكل نجمة تمتلئ، «ووش» لامع لطيران النجمة، أجراس تتصاعد مع إضاءة الكوكبة، ودوي ناعم للمتوسط
# الاستخدام: python3 mus21.py events.json out.wav   (events من window.EVENTS في stars.html)
import sys, json, wave, numpy as np
SR=44100; rng=np.random.default_rng(171)
def env(n,a,r): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/r)
def mtof(m): return 440*2**((m-69)/12)
def lpf(x,c): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(f/c)**4); return np.fft.irfft(X,len(x))
def hpf(x,c): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1-1/(1+(f/c)**4); return np.fft.irfft(X,len(x))
def reverb(x,dec=3.0,mix=.35):
    n=int(dec*SR); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*5/dec); ir=lpf(ir,6000); ir/=np.sqrt((ir**2).sum())
    y=np.fft.irfft(np.fft.rfft(x,len(x)+n)*np.fft.rfft(ir,len(x)+n))[:len(x)]; return x*(1-mix)+y*mix*3
def add(b,x,t,g=1):
    i=int(t*SR)
    if i>=len(b) or i+len(x)<=0: return
    j=min(len(b),i+len(x)); b[max(0,i):j]+=x[max(0,-i):j-i]*g
def celesta(m,d=1.0):
    n=int(d*SR); t=np.arange(n)/SR; f=mtof(m); x=np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t/.05)+.15*np.sin(2*np.pi*f*2*t)
    return x*env(n,.002,.45)*.18
def harp(m,d=1.2):
    n=int(d*SR); f=mtof(m); p=max(2,int(SR/f)); buf=lpf(np.tile(rng.uniform(-1,1,p),4),3000)[:p]; out=np.zeros(n)
    for i in range(n): out[i]=buf[i%p]; buf[i%p]=.5*(buf[i%p]+buf[(i+1)%p])*.997
    return out*.18
def pizz(m,d=.4): n=int(d*SR); t=np.arange(n)/SR; return lpf(np.sin(2*np.pi*mtof(m)*t)+.3*np.sin(2*np.pi*mtof(m)*2*t),800)*env(n,.003,.12)*.5
def chordp(ms,d=.3): n=int(d*SR); t=np.arange(n)/SR; x=sum(np.sin(2*np.pi*mtof(m)*t)+.3*np.sin(2*np.pi*mtof(m)*2*t) for m in ms)/len(ms); return lpf(x,2500)*env(n,.004,.1)*.18
def strings(ms,d):
    n=int(d*SR); t=np.arange(n)/SR; x=sum(sum(np.sin(2*np.pi*mtof(m)*k*(1+.004*s)*t)/k for k in range(1,6)) for m in ms for s in (-1,0,1))
    return lpf(x/len(ms),1800)*np.minimum(1,t/.6)*np.minimum(1,(d-t)/.5)*.035
def ting(m): n=int(.7*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*mtof(m)*t)+.4*np.sin(2*np.pi*mtof(m)*2.76*t)*np.exp(-t/.08))*env(n,.001,.25)*.2
def sparkle(d=.8):
    n=int(d*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for k in range(14): i=int(k/14*d*SR); f=2000+k*180; tt=t[:n-i]; x[i:]+=np.sin(2*np.pi*f*tt)*np.exp(-tt/.06)*.08
    return x+hpf(rng.standard_normal(n),5000)*np.sin(np.pi*t/d)*.05
def boom(): n=int(2*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(45+30*np.exp(-t/.2))/SR)*np.exp(-t/.8)*.5
def build(E):
    bpm=E["bpm"]; b=60/bpm; T=E["total"]; N=int((T+.4)*SR)
    D=np.zeros(N); M=np.zeros(N); FX=np.zeros(N)
    r0,con,avg,lg=E["rates"][0],E["cons"],E["avg"],E["logo"]
    prog=[(48,[64,67,72]),(45,[64,69,72]),(41,[65,69,72]),(43,[62,67,71])]  # C Am F G
    mel=[(76,3),(79,1),(77,2),(76,3),(74,3),(72,3),(74,2),(76,1),(72,3)]
    BAR=3*b; nbar=int(T/BAR)+1
    for k in range(nbar):
        t0=k*BAR; root,ch=prog[k%4]
        if t0>=lg+2*BAR: break
        add(M,pizz(root-12),t0,1); add(M,chordp(ch),t0+b,1); add(M,chordp(ch),t0+2*b,.9)
        if k%2==0: add(M,strings([m-12 for m in ch],2*BAR),t0,1 if t0>=r0 else .6)
        if t0>=con:
            for i,m in enumerate([ch[0]+12,ch[1]+12,ch[2]+12]): add(M,harp(m),t0+i*b,1)
    # لحن السيليستا بعد بدء التقييمات
    t=r0; i=0
    while t<lg:
        m,l=mel[i%len(mel)]; add(M,celesta(m+12),t,1); t+=l*b; i+=1
    for i,t in enumerate(E["stars"]): add(FX,ting(84+(i%5)*2),t,1)
    for t in E["flies"]: add(FX,sparkle(),t,1)
    for i,t in enumerate(E["dots"]): add(FX,ting(79+i*2),t,.8)
    add(FX,boom(),avg,1); add(FX,sparkle(1.2)*1.4,lg,1)
    x=D+reverb(M,2.6,.3)*.95+reverb(FX,1.8,.3)
    fo=int(2*SR); x=x[:int(T*SR)]; x[-fo:]*=np.linspace(1,0,fo)
    x=np.tanh(x*1.1); return x/np.max(np.abs(x))*.6
if __name__=="__main__":
    E=json.load(open(sys.argv[1])); x=build(E)
    st=np.stack([x,np.roll(x,int(.013*SR))*.96],1)
    w=wave.open(sys.argv[2],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close(); print("ok")
