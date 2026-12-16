import os
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figuras")
os.makedirs(FIG, exist_ok=True)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
NAVY="#1f3b57"; BLUE="#2c5f8a"; LB="#e8eef5"; RED="#b03a2e"; GR="#555555"
def box(ax,x,y,w,h,t,fc=LB,ec=NAVY,fs=9.5,bold=False):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.02,rounding_size=0.08",fc=fc,ec=ec,lw=1.4))
    ax.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=fs,color="#1a1a1a",fontweight="bold" if bold else "normal",linespacing=1.25)
def arr(ax,x1,y1,x2,y2,c=NAVY,ls="-",lw=1.6):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle="-|>",mutation_scale=13,color=c,lw=lw,linestyle=ls))
# ---------- Figura 2: diagrama de bloques ----------
fig,ax=plt.subplots(figsize=(9.6,3.9),dpi=220); ax.set_xlim(0,12); ax.set_ylim(0,5); ax.axis("off")
w,h,y=1.62,1.35,2.6
xs=[0.1,2.08,4.06,6.04,8.02,10.0]
T=["Fuente\n(batería o red)","Circuito de carga\n(convertidor de\nalta tensión)","Capacitor C\nE$_{alm}$ = ½·C·V$_0^2$","Relé de\ndescarga S","Inductor L\n+ R$_{int}$\n(forma el pulso)","Electrodos\ny paciente\n(R$_L$ ≈ 25–175 Ω)"]
for i,(x,t) in enumerate(zip(xs,T)):
    box(ax,x,y,w,h,t,fc=("#fdeeee" if i==5 else LB),ec=(RED if i==5 else NAVY))
    if i<5: arr(ax,x+w+0.02,y+h/2,xs[i+1]-0.02,y+h/2)
box(ax,2.6,0.25,4.4,1.05,"Control: selector de energía E$_{sel}$,\nbotones CARGA y DESCARGA",fc="#f4f4f4",ec=GR)
arr(ax,3.4,1.32,2.9,y-0.02,c=GR,ls="--",lw=1.2); arr(ax,6.2,1.32,6.85,y-0.02,c=GR,ls="--",lw=1.2)
ax.text(5.05,4.35,"Fase de carga: el capacitor llega a V$_0$",ha="center",fontsize=9,color=BLUE,style="italic")
ax.text(8.9,4.35,"Fase de descarga: circuito RLC serie",ha="center",fontsize=9,color=RED,style="italic")
ax.annotate("",xy=(1.0,4.15),xytext=(6.9,4.15),arrowprops=dict(arrowstyle="-",color=BLUE,lw=1));
ax.annotate("",xy=(6.1,4.05),xytext=(11.6,4.05),arrowprops=dict(arrowstyle="-",color=RED,lw=1))
fig.tight_layout(); fig.savefig(os.path.join(FIG,"Fig03_diagrama_bloques.png"),bbox_inches="tight",facecolor="white")
# ---------- Figura 3: curvas de amortiguamiento ----------
L=50e-3; C=38e-6; V0=3554.09
w0=1/np.sqrt(L*C); Rc=2*np.sqrt(L/C)
t=np.linspace(0,20e-3,4000)
def i_t(R):
    a=R/(2*L)
    if R<Rc-1e-9:
        wd=np.sqrt(w0**2-a**2); return V0/(wd*L)*np.exp(-a*t)*np.sin(wd*t)
    if abs(R-Rc)<1e-6: return V0/L*t*np.exp(-a*t)
    s=np.sqrt(a**2-w0**2); return V0/(2*s*L)*(np.exp((-a+s)*t)-np.exp((-a-s)*t))
fig,ax=plt.subplots(figsize=(8,3.9),dpi=220)
for R,c,lab in [(35,"#1f77b4","Subamortiguada, R = 35 Ω"),(60,"#2ca02c","Subamortiguada, R = 60 Ω (R$_L$ = 50 Ω)"),(Rc,"#ff7f0e","Crítica, R = 2√(L/C) = %.1f Ω"%Rc),(185,"#d62728","Sobreamortiguada, R = 185 Ω")]:
    ax.plot(t*1e3,i_t(R),color=c,lw=2,label=lab)
ax.axhline(0,color="k",lw=0.8)
ax.set_xlabel("Tiempo desde el cierre del relé (ms)"); ax.set_ylabel("Corriente i(t) (A)")
ax.set_xlim(0,20); ax.grid(alpha=0.3); ax.legend(fontsize=8.5,loc="upper right")
ax.set_title("L = 50 mH, C = 38 µF, V$_0$ = 3554 V", fontsize=9.5, color=GR)
ax.annotate("fase inversa",xy=(5.5,-8.5),xytext=(9.0,-6.5),fontsize=8.5,color="#1f77b4",arrowprops=dict(arrowstyle="->",color="#1f77b4"))
fig.tight_layout(); fig.savefig(os.path.join(FIG,"Fig04_amortiguamiento_RLC.png"),facecolor="white")
print("Rc",Rc,"w0",w0)
# ---------- Figura 4: verificación ----------
fig,ax=plt.subplots(figsize=(9.6,3.3),dpi=220); ax.set_xlim(0,12); ax.set_ylim(0.55,3.35); ax.axis("off")
box(ax,0.1,1.3,2.2,1.5,"Desfibrilador\nbajo prueba\n(selector en E$_{sel}$)")
box(ax,3.0,1.0,3.3,2.1,"Analizador de desfibriladores\nplacas de contacto +\ncarga resistiva no inductiva\nde 50 Ω",fc="#eef6ee",ec="#2e7d32")
box(ax,7.0,1.3,2.15,1.5,"Registro de v(t) e i(t)\nE$_{ent}$ = ∫ v·i dt")
box(ax,9.75,1.3,2.15,1.5,"Error = (E$_{ent}$ − E$_{sel}$)/E$_{sel}$\n¿dentro de la\ntolerancia?\n(p. ej., ±15 %)",fc="#fff7e6",ec="#b26a00",fs=9)
arr(ax,2.32,2.05,2.98,2.05); arr(ax,6.32,2.05,6.98,2.05); arr(ax,9.17,2.05,9.73,2.05)
ax.text(2.65,2.25,"palas",ha="center",fontsize=8.5,color=GR)
ax.text(10.82,0.85,"Sí: apto   ·   No: fuera de servicio",ha="center",fontsize=8.8,color="#b26a00")
fig.tight_layout(); fig.savefig(os.path.join(FIG,"Fig07_esquema_verificacion.png"),bbox_inches="tight",facecolor="white")
