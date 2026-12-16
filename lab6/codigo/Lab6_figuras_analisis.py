import os
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figuras")
os.makedirs(FIG, exist_ok=True)
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':0.3})
NAVY='#1f3b57'; C1='#1f77b4'; C2='#2ca02c'; C3='#d62728'; OR='#ff7f0e'
# ---- Fig 28: etapa C
fig,ax=plt.subplots(1,2,figsize=(10,3.9),gridspec_kw={'width_ratios':[1,1.25]})
eq=['Equipo 1\n(nominal)','Equipo 2\n(0.9·C1)','Equipo 3\n(Rint = 25 Ω)']; E=[199.97,179.97,159.98]
a=ax[0]; a.axhspan(170,230,color='#2ca02c',alpha=0.12,label='Tolerancia ±15 % (170–230 J)')
a.axhline(200,color='gray',ls='--',lw=1,label='Energía seleccionada (200 J)')
b=a.bar(eq,E,color=[C1,OR,C3],width=0.55)
for r,v,t in zip(b,E,['Cumple','Cumple','No cumple']): a.text(r.get_x()+r.get_width()/2,v+3,f'{v:.2f} J\n{t}',ha='center',fontsize=9)
a.set_ylim(140,250); a.set_ylabel('Eent sobre 50 Ω (J)'); a.set_title('(a) Dictamen por energía entregada',fontsize=10)
a.legend(fontsize=8,loc='upper right'); a.grid(axis='x',visible=False)
a=ax[1]; mags=['Eent','Ipico','T10']; e2=[-10.0,-2.1,-8.6]; e3=[-20.0,-13.4,21.7]; x=np.arange(3); w=0.36
b2=a.bar(x-w/2,e2,w,color=OR,label='Equipo 2 (C1 −10 %)'); b3=a.bar(x+w/2,e3,w,color=C3,label='Equipo 3 (Rint = 25 Ω)')
for bb in (b2,b3):
    for r in bb:
        v=r.get_height(); a.text(r.get_x()+r.get_width()/2, v+(1 if v>=0 else -1), f'{v:+.1f} %'.replace('-','−'),ha='center',va='bottom' if v>=0 else 'top',fontsize=9)
a.axhline(0,color='k',lw=0.8)
a.set_xticks(x,mags); a.set_ylabel('Cambio respecto al equipo 1 (%)'); a.set_ylim(-28,30)
a.set_title('(b) Sensibilidad de cada magnitud a la falla',fontsize=10); a.legend(fontsize=8,loc='upper left'); a.grid(axis='x',visible=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"Fig28_EtapaC_dictamen_sensibilidad.png"),dpi=200); plt.close()
# ---- Fig 29: Lown vs BTE
L=0.05; C=38e-6; V0=3554.09
def lown(R,t):
    a_=R/(2*L); w0=1/np.sqrt(L*C)
    if a_<w0:
        wd=np.sqrt(w0**2-a_**2); return V0/(wd*L)*np.exp(-a_*t)*np.sin(wd*t)
    s=np.sqrt(a_**2-w0**2); return V0/(2*s*L)*(np.exp((-a_+s)*t)-np.exp((-a_-s)*t))
Cb=100e-6; Vb=1800.0; k1=0.5; k2=0.3/0.5   # fase 1 hasta 50 % de V0; fase 2 hasta 30 % de V0
def bte(R,t):
    tau=R*Cb; t1=tau*np.log(1/k1); t2=tau*np.log(1/k2)
    i=np.where(t<t1, Vb/R*np.exp(-t/tau), 0.0)
    v1=Vb*k1; i=np.where((t>=t1)&(t<t1+t2), -v1/R*np.exp(-(t-t1)/tau), i); return i
t=np.linspace(0,0.02,4000)
fig,ax=plt.subplots(1,3,figsize=(12,3.8),gridspec_kw={'width_ratios':[1,1,0.9]})
cols={25:C3,50:C1,100:C2}
for R in (25,50,100):
    ax[0].plot(t*1e3,lown(R+10,t),color=cols[R],label=f'RL = {R} Ω')
    ax[1].plot(t*1e3,bte(R,t),color=cols[R],label=f'RL = {R} Ω')
ax[0].set_title('(a) Onda de Lown (modelo del grupo, 200 J)',fontsize=10); ax[1].set_title('(b) Onda BTE con inclinación fija (ilustrativa)',fontsize=10)
for a in ax[:2]: a.axhline(0,color='k',lw=0.7); a.set_xlabel('Tiempo desde el inicio del choque (ms)'); a.set_ylabel('Corriente (A)'); a.legend(fontsize=8)
ax[1].set_xlim(0,12)
RL=np.array([25,50,75,100,125,150,175]); Eb=np.array([171.38,199.97,211.74,218.16,222.21,224.99,227.01])
ax[2].plot(RL,Eb/200*100,'o-',color=NAVY,label='Lown, V0 fijo (Tabla 2)')
ax[2].plot(RL,np.full(7,100),'s--',color=OR,label='BTE, inclinación fija')
ax[2].axhspan(85,115,color='#2ca02c',alpha=0.1,label='Tolerancia ±15 %')
ax[2].set_xlabel('RL (Ω)'); ax[2].set_ylabel('Energía entregada (% de la nominal)'); ax[2].set_ylim(80,120)
ax[2].set_title('(c) Energía entregada según RL',fontsize=10); ax[2].legend(fontsize=8,loc='lower right')
fig.tight_layout(); fig.savefig(os.path.join(FIG,"Fig29_Lown_vs_BTE.png"),dpi=200); plt.close()
# ---- Fig 30: desarme
E0=432.0; tl=38000; td=3.8
t=np.logspace(-1,5,600)
fig,a=plt.subplots(figsize=(7.6,3.6))
a.plot(t,E0*np.exp(-2*t/tl),color=C1,lw=2,label='Solo fuga por S1 abierto (1 GΩ, τ = 38 000 s)')
a.plot(t,E0*np.exp(-2*t/td),color=C3,lw=2,label='Resistencia de desarme de 100 kΩ (τ = 3.8 s)')
for x,y,txt,c,off in [(60,430.6,'1 min: 430.6 J',C1,(6,-14)),(3600,357.4,'1 h: 357.4 J',C1,(-78,-6)),(8.75,4.32,'8.75 s: 4.32 J (1 %)',C3,(10,28))]:
    a.plot(x,y,'o',color=c); a.annotate(txt,(x,y),textcoords='offset points',xytext=off,fontsize=9,color=c)
a.set_xscale('log'); a.set_xlabel('Tiempo después de cargar, sin descargar (s, escala logarítmica)'); a.set_ylabel('Energía en el capacitor (J)')
a.set_ylim(0,470); a.set_title('C1 = 38 µF cargado a 4768.32 V (360 J seleccionados, Ealm = 432 J)',fontsize=10); a.legend(fontsize=8,loc='center',bbox_to_anchor=(0.49,0.6))
fig.tight_layout(); fig.savefig(os.path.join(FIG,"Fig30_desarme.png"),dpi=200); plt.close()
# energy check for BTE
for R in (25,50,100):
    tt=np.linspace(0,0.05,500001); i=bte(R,tt); print(R, np.trapezoid(i**2*R,tt))
