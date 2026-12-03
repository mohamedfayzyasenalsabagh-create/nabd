# موسيقى «نيو سول» مولّدة لريل المجسّمات الليلي (88bpm): بيانو رودس بكوردات تاسعة دافئة مع تريمولو، باص عميق ناعم،
# طبول متأخرة قليلاً عن الإيقاع (laid-back) مع هاي هات سادس عشر متأرجح وسنير خشبي
# مؤثرات: رنّة الإشعار، ارتطام القاعدة، صعود نغمي لكل عمود، نقرة التفعيل، وختام بكورد رودس
# الاستخدام: python3 mus25.py events.json out.wav   (events من window.EVENTS في iso.html)
import sys, json, wave, numpy as np
SR=44100; rng=np.random.default_rng(251)
def env(n,a,r): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/r)
def mtof(m): return 440*2**((m-69)/12)
def lpf(x,c): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(f/c)**4); return np.fft.irfft(X,len(x))
def hpf(x,c): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1-1/(1+(f/c)**4); return np.fft.irfft(X,len(x))
def reverb(x,dec=2.0,mix=.22):
    n=int(dec*SR); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*5/dec); ir=lpf(ir,4500); ir/=np.sqrt((ir**2).sum())
    y=np.fft.irfft(np.fft.rfft(x,len(x)+n)*np.fft.rfft(ir,len(x)+n))[:len(x)]; return x*(1-mix)+y*mix*3
def add(b,x,t,g=1):
    i=int(t*SR)
    if i>=len(b) or i+len(x)<=0: return
    j=min(len(b),i+len(x)); b[max(0,i):j]+=x[max(0,-i):j-i]*g
def rhodes(ms,d):  # رودس: جيبية مع تعديل ترددي خفيف (جرس) وتريمولو
    n=int(d*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for m in ms:
        f=mtof(m); x+=np.sin(2*np.pi*f*t+1.2*np.exp(-t/.25)*np.sin(2*np.pi*f*14*t)*.3+np.exp(-t/.08)*np.sin(2*np.pi*f*t))*np.exp(-t/1.6)
    trem=1+.18*np.sin(2*np.pi*4.5*t)
    return lpf(x/len(ms),2600)*trem*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.08)*.32
def bass(m,d): n=int(d*SR); t=np.arange(n)/SR; x=np.sin(2*np.pi*mtof(m)*t)+.25*np.sin(4*np.pi*mtof(m)*t); return x*np.minimum(1,t/.01)*np.exp(-t/(d*.9))*.5
def kick(): n=int(.35*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(48+90*np.exp(-t/.03))/SR)*np.exp(-t/.18)*.8
def snare():
    n=int(.25*SR); t=np.arange(n)/SR; x=lpf(hpf(rng.standard_normal(n),700),5000)*np.exp(-t/.07)*.6+np.sin(2*np.pi*230*t)*np.exp(-t/.04)*.5
    return x*.7
def hat(g): n=int(.05*SR); return hpf(rng.standard_normal(n),8000)*env(n,.0005,.012)*.18*g
def chime(): n=int(1.4*SR); t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,d in ((1046.5,.6),(1568,.5),(2093,.3)))*.2
def thud(): n=int(.6*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(70+60*np.exp(-t/.05))/SR)*np.exp(-t/.2)*.7+lpf(rng.standard_normal(n),900)*np.exp(-t/.06)*.3
def rise(m): n=int(.5*SR); t=np.arange(n)/SR; f=mtof(m)*(.5+.5*np.minimum(1,t/.18)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,t/.02)*np.exp(-t/.25)*.35
def click(): n=int(.07*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*1300*t)*np.exp(-t/.01)*.55
def build(E):
    bpm=E["bpm"]; b=60/bpm; T=E["total"]; N=int((T+.5)*SR)
    D=np.zeros(N); M=np.zeros(N); FX=np.zeros(N); lg=E["logo"]; nt=E["notif"]
    prog=[(51,[55,58,62,65]),(50,[53,57,60,64]),(43,[58,62,65,69]),(48,[55,58,62,63])]  # Ebmaj9 Dm9 Gm9 Cm9
    lag=.018
    nbar=int(T/(4*b))+1
    for B4 in range(nbar):
        t0=B4*4*b; root,ch=prog[B4%4]
        if t0>=lg: break
        add(M,rhodes(ch,2.6*b),t0,1); add(M,rhodes(ch,1.2*b),t0+2.75*b,.6)
        if t0+4*b>nt:
            add(M,bass(root-12,1.4*b),t0,1); add(M,bass(root-12,.8*b),t0+1.75*b,.8); add(M,bass(root-5,1.2*b),t0+2.5*b,.8)
            for k in range(16):
                sw=.25*b*(.12 if k%2 else 0)
                add(D,hat(1 if k%2==0 else .55),t0+k*b/4+sw+lag,1)
            add(D,kick(),t0+lag,1); add(D,kick(),t0+1.75*b+lag,.7); add(D,kick(),t0+2.5*b+lag,.9)
            add(D,snare(),t0+b+lag*2,1); add(D,snare(),t0+3*b+lag*2,1)
    add(FX,chime(),nt+.05,1); add(FX,thud(),E["plate"],1)
    for i,t in enumerate(E["rises"]): add(FX,rise(72+[0,4,7,12][i%4]),t,1)
    add(FX,click(),E["tap"],1); add(FX,chime(),E["tap"]+.3,.6)
    add(M,rhodes([51,58,62,65,70],4),lg,1.4)
    x=D*.85+reverb(M,1.8,.2)*1.0+FX
    fo=int(1.8*SR); x=x[:int(T*SR)]; x[-fo:]*=np.linspace(1,0,fo)
    x=np.tanh(x*1.1); return x/np.max(np.abs(x))*.6
if __name__=="__main__":
    E=json.load(open(sys.argv[1])); x=build(E)
    st=np.stack([x,np.roll(x,int(.011*SR))*.96],1)
    w=wave.open(sys.argv[2],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close(); print("ok")
