# موسيقى «تانغو» مولّدة لريل الباوهاوس (120bpm): باص بإيقاع الهابانيرا (ثُمن منقوط + سدس عشر + ثُمنان)، باندونيون (قصبي بنغمتين متباعدتين قليلاً)،
# كوردات وتريات «ماركاتو» قصيرة على كل ضربة مع لكنة، ولحن كمان بنفس الباندونيون في المقاطع الوسطى
# مؤثرات: نقر لوحة المفاتيح، نقرة المربّع، «طوك» خشبي لكل عمود، ضربة لكل بلاطة، نقرة الدفع، رنّة صندوق المال، وختم
# الاستخدام: python3 mus26.py events.json out.wav   (events من window.EVENTS في bauhaus.html)
import sys, json, wave, numpy as np
SR=44100; rng=np.random.default_rng(261)
def env(n,a,r): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/r)
def mtof(m): return 440*2**((m-69)/12)
def lpf(x,c): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(f/c)**4); return np.fft.irfft(X,len(x))
def hpf(x,c): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1-1/(1+(f/c)**4); return np.fft.irfft(X,len(x))
def reverb(x,dec=1.4,mix=.16):
    n=int(dec*SR); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*5/dec); ir=lpf(ir,5000); ir/=np.sqrt((ir**2).sum())
    y=np.fft.irfft(np.fft.rfft(x,len(x)+n)*np.fft.rfft(ir,len(x)+n))[:len(x)]; return x*(1-mix)+y*mix*3
def add(b,x,t,g=1):
    i=int(t*SR)
    if i>=len(b) or i+len(x)<=0: return
    j=min(len(b),i+len(x)); b[max(0,i):j]+=x[max(0,-i):j-i]*g
def sq(f,n,duty=.35): t=np.arange(n)/SR; return np.where((f*t)%1<duty,1.,-1.)
def bando(ms,d):  # باندونيون: موجتان مربعتان بعرض نبضة مختلف مع ارتجاف خفيف
    n=int(d*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for m in ms: f=mtof(m); x+=sq(f*(1+.0025),n,.3)+sq(f*(1-.0025),n,.42)
    x=lpf(hpf(x/len(ms),200),2400)*(1+.06*np.sin(2*np.pi*5.5*t))
    return x*np.minimum(1,t/.03)*np.minimum(1,np.maximum(0,(d-t)/.05))*.16
def stab(ms,d=.16,acc=1):
    n=int(d*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for m in ms: f=mtof(m); x+=sum(np.sin(2*np.pi*f*h*t)/h for h in range(1,8))
    return lpf(x/len(ms),3500)*np.minimum(1,t/.004)*np.exp(-t/.07)*.2*acc
def bass(m,d): n=int(d*SR); t=np.arange(n)/SR; f=mtof(m); x=np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)+.2*np.sin(6*np.pi*f*t); return x*np.minimum(1,t/.005)*np.exp(-t/(d*.8))*.45
def keyc(): n=int(.04*SR); return hpf(rng.standard_normal(n),2000)*np.exp(-np.arange(n)/SR/.006)*.35
def click(): n=int(.07*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*1200*t)*np.exp(-t/.01)*.55
def wood(f=900): n=int(.12*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.7*t))*np.exp(-t/.025)*.35
def thump(): n=int(.3*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(60+70*np.exp(-t/.03))/SR)*np.exp(-t/.12)*.7
def cash(): n=int(1.2*SR); t=np.arange(n)/SR; return (sum(np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,d in ((2093,.5),(2637,.4),(3136,.3)))*.18+hpf(rng.standard_normal(n),3000)*np.exp(-t/.03)*.2)
def build(E):
    bpm=E["bpm"]; b=60/bpm; T=E["total"]; N=int((T+.5)*SR)
    D=np.zeros(N); M=np.zeros(N); FX=np.zeros(N); lg=E["logo"]; s1=E["scenes"][0]
    prog=[(45,[57,60,64]),(45,[57,60,64]),(50,[57,62,65]),(52,[56,59,64])]  # Am Am Dm E
    mel=[[76,74,72,71],[72,71,69,68],[69,71,72,74],[76,None,75,76]]
    nbar=int(T/(4*b))+1
    for B4 in range(nbar):
        t0=B4*4*b; root,ch=prog[B4%4]
        if t0>=lg: break
        main=t0>=s1
        for k,(off,dd) in enumerate(((0,.75),(.75,.25),(1,.5),(1.5,.5))):  # هابانيرا على نصف البار
            for h in (0,2): add(M,bass(root-12+(7 if k==3 else 0),dd*b*.9),t0+(h+off)*b,1 if main else .6)
        for k in range(4): add(M,stab([m+12 for m in ch],.16,1.3 if k in (0,3) else .8),t0+k*b,1 if main else .5)
        if main:
            add(M,bando(ch,3.8*b),t0,.8)
            if B4%2==1 or t0>=E["scenes"][2]:
                for i,m in enumerate(mel[B4%4]):
                    if m: add(M,bando([m],b*.9),t0+i*b,.9)
        if B4%2==1: add(D,wood(700),t0+3.5*b,.6)
    for k in range(int(1.1*12)): add(FX,keyc(),E["type"]+k/12,.8)
    for k in range(6): add(FX,keyc(),E["type"]+1.1+k/12,.8)
    add(FX,click(),E["check"],1)
    for i,t in enumerate(E["bars"]): add(FX,wood(1000-i*90),t,1)
    for t in E["tiles"]: add(FX,thump(),t,1)
    add(FX,click(),E["tap"],1); add(FX,click(),E["ok"],1); add(FX,cash(),E["ok"]+.2,1); add(FX,thump(),E["ok"]+.2,.8)
    add(M,stab([57,64,69,72,76],.6,2),lg,1); add(M,bando([57,64,69],2.5),lg,1)
    x=D*.8+reverb(M,1.3,.15)*1.0+FX
    fo=int(1.8*SR); x=x[:int(T*SR)]; x[-fo:]*=np.linspace(1,0,fo)
    x=np.tanh(x*1.1); return x/np.max(np.abs(x))*.6
if __name__=="__main__":
    E=json.load(open(sys.argv[1])); x=build(E)
    st=np.stack([x,np.roll(x,int(.011*SR))*.96],1)
    w=wave.open(sys.argv[2],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close(); print("ok")
