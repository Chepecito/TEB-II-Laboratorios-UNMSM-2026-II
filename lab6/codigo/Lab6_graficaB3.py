import os
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figuras")
os.makedirs(FIG, exist_ok=True)
# Laboratorio 6 TEB II - Grafica B3: Ipico y Eent en funcion de RL (selector en 200 J, C1 = 38 uF)
# Valores tomados del registro de mediciones de LTspice (Lab6_EtapaB.log)
import matplotlib.pyplot as plt
RL   = [25, 50, 75, 100, 125, 150, 175]
Ipk  = [54.421043396, 40.705745697, 32.3230056763, 26.7139816284, 22.7169284821, 19.7337093353, 17.4269962311]
Eent = [171.379604018, 199.966670003, 211.739793188, 218.16198294, 222.205740501, 224.985592179, 227.012290633]
fig, ax1 = plt.subplots(figsize=(7.5, 4.2), dpi=200)
c1, c2 = "#1f4e79", "#c0392b"
ax1.plot(RL, Ipk, "o-", color=c1, lw=2, label="I$_{pico}$")
ax1.set_xlabel("R$_L$ (Ω)"); ax1.set_ylabel("I$_{pico}$ (A)", color=c1)
ax1.tick_params(axis="y", labelcolor=c1); ax1.set_xticks(RL); ax1.set_ylim(0, 60); ax1.grid(alpha=0.3)
ax2 = ax1.twinx()
ax2.plot(RL, Eent, "s--", color=c2, lw=2, label="E$_{ent}$")
ax2.set_ylabel("E$_{ent}$ (J)", color=c2); ax2.tick_params(axis="y", labelcolor=c2); ax2.set_ylim(150, 240)
ax2.axhline(200, color=c2, lw=0.8, ls=":"); ax2.text(176, 201.5, "200 J", color=c2, fontsize=8, ha="right")
for a in (ax1,): a.axvline(76.7, color="gray", lw=0.8, ls=":")
ax1.text(78, 57, "76.7 Ω (media)", color="gray", fontsize=8)
h1, l1 = ax1.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1+h2, l1+l2, loc="lower center", frameon=True)
fig.tight_layout(); fig.savefig(os.path.join(FIG,"Fig22_B3_Ipico_Eent_vs_RL.png")); print("ok")
