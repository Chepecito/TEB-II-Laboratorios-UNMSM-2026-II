"""
Taller de Equipos Biomédicos II – Laboratorio 4: alarmas del monitor de O2 (LTspice).

Lee los CSV de data/ y calcula:
  - umbrales de los comparadores U2 (FiO2 baja) y U3 (técnica) para VCC = 12 V y 9 V
  - diferencias banco − teórico y banco − simulado con el VOS del grupo (Tabla 4)
  - punto de activación teórico FiO2_act = (300 − 21·VOS[mV]) / 10 y su
    diferencia con la rampa simulada (Tabla 5)
  - resumen de las fallas F1–F5 frente a la condición sin falla (Tabla 3)
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
G = 1 + 20e3 / 1e3          # ganancia de U1
SENS = 0.010                # V en TP2 por punto de FiO2


def leer(nombre):
    with open(ROOT / "data" / nombre, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def umbrales(vcc):
    v_baja = vcc * 1e3 / (39e3 + 1e3)
    v_tec = vcc * 1e3 / (10e3 + 1e3)
    return v_baja, v_tec


def main():
    for vcc in (12, 9):
        vb, vt = umbrales(vcc)
        print(f"VCC = {vcc:>2} V   U2 (FiO2 baja) {vb:.3f} V = {vb / SENS:5.1f} %"
              f"   U3 (técnica) {vt:.3f} V = {vt / SENS:5.1f} %")

    print("\nEtapa A – TP2 (mV)")
    print(f"{'FiO2':>5}{'banco−teórico':>15}{'banco−sim(VOS grupo)':>22}{'parte del offset':>18}")
    for f in leer("tp2_etapa_a.csv"):
        teo, sim, banco = (float(f[k]) for k in ("tp2_teorico_V", "tp2_sim_vos_grupo_V", "tp2_banco_V"))
        d_teo, d_sim = (banco - teo) * 1e3, (banco - sim) * 1e3
        parte = (sim - teo) / (banco - teo) * 100
        print(f"{f['fio2_pct']:>4}%{d_teo:>+13.0f}{d_sim:>+20.0f}{parte:>17.0f} %")

    print("\nEtapa B – punto de activación de la alarma de FiO2 baja")
    print(f"{'VOS (mV)':>9}{'teórico':>10}{'rampa':>10}{'dif.':>9}{'t en alarma (caso 95)':>24}")
    for f in leer("alarma_vos.csv"):
        vos = float(f["vos_mV"])
        teo = (300 - G * vos) / 10
        sim = f["rampa_fio2_act_pct"]
        dif = f"{float(sim) - teo:+.4f}" if sim else "—"
        sim_txt = f"{float(sim):.2f} %" if sim else "no activa"
        print(f"{vos:>9.2f}{teo:>9.2f}%{sim_txt:>10}{dif:>9}{float(f['caso95_t_en_alarma_s']):>21.1f} s")

    print("\nEtapa C – alarmas que cambian respecto a la condición sin falla")
    filas = leer("fallas.csv")
    base = filas[0]
    claves = [k for k in base if k.startswith(("baja_", "tecnica_"))]
    for f in filas[1:]:
        cambios = [f"{k.replace('_', ' a ')} %: {base[k]}→{f[k]}" for k in claves if f[k] != base[k]]
        print(f"{f['condicion']:<3} {f['descripcion']:<40} lectura {f['lectura_21_pct']:>6} / "
              f"{f['lectura_100_pct']:>6} %   " + ("; ".join(cambios) or "sin cambios (no se detecta)"))


if __name__ == "__main__":
    main()
