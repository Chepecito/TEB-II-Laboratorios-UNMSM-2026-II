"""Modelo del monitor de O2 (Guía Lab 5 TEB II) - equivalente a la netlist LTspice."""
import numpy as np
VEE = -12.0
def monitor(fio2, S=0.010, VOS=0.0, VCC=12.0, RF=20e3, Rg=1e3):
    fio2 = np.asarray(fio2, dtype=float)
    tp1 = fio2 * S / 21.0                       # B1: V(fio2)*S/21
    tp2 = np.clip((1 + RF/Rg) * (tp1 + VOS), VEE, VCC)   # U1 no inversor
    th_baja = VCC * 1e3/(39e3+1e3)              # VCC/40
    th_tec  = VCC * 1e3/(10e3+1e3)              # VCC/11
    al_baja = np.where(th_baja > tp2, VCC, VEE) # U2: + = VCC/40, - = TP2
    al_tec  = np.where(tp2 > th_tec, VCC, VEE)  # U3: + = TP2, - = VCC/11
    return tp1, tp2, al_baja, al_tec, th_baja, th_tec
