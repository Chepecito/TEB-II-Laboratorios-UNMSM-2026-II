"""
Taller de Equipos Biomédicos II – Laboratorio 5: mantenimiento preventivo y
predictivo de un monitor de O2 (LTspice).

Lee los CSV de data/ y calcula:
  - Etapa A: lecturas y estado de alarmas de cada equipo con el modelo
    Lectura = 100·(1 + RF/Rg)·(FiO2·S/21 + VOS), umbrales VCC/40 y VCC/11,
    y las compara con la simulación (Tabla 1)
  - Etapa B: S_min = 0.21 V / (1 + RFmax/Rg) y mes de reemplazo con la recta ajustada
  - Etapa C: pérdida tolerada entre calibraciones e intervalo máximo de calibración
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RG = 1e3


def leer(nombre):
    with open(ROOT / "data" / nombre, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def lectura(fio2, s, vos, rf):
    return 100 * (1 + rf / RG) * (fio2 * s / 21 + vos)


def main():
    print("Etapa A – modelo frente a simulación")
    print(f"{'Equipo':<12}{'L21 mod/sim':>16}{'L100 mod/sim':>17}{'Alarma baja 25/35':>20}"
          f"{'Técnica 100':>13}{'Umbral baja':>13}")
    for e in leer("equipos.csv"):
        s, vos = float(e["S_mV"]) / 1e3, float(e["VOS_mV"]) / 1e3
        vcc, rf = float(e["VCC_V"]), float(e["RF_kohm"]) * 1e3
        l21, l100 = lectura(21, s, vos, rf), lectura(100, s, vos, rf)
        ub, ut = vcc / 40 * 100, vcc / 11 * 100
        a25 = "Act" if lectura(25, s, vos, rf) < ub else "Inact"
        a35 = "Act" if lectura(35, s, vos, rf) < ub else "Inact"
        tec = "Act" if l100 > ut else "Inact"
        print(f"{e['equipo']:<12}{l21:>7.2f}/{float(e['P2_lectura21_pct']):<7.2f}"
              f"{l100:>8.1f}/{float(e['P3_lectura100_pct']):<7.1f}{a25 + ' / ' + a35:>19}"
              f"{tec:>13}{ub:>11.1f} %")

    p = {f["parametro"]: float(f["valor"]) for f in leer("celda_tendencia.csv")}
    s0, m = p["ordenada_recta"], -p["pendiente_recta"]
    s_min = 0.21 / (1 + p["RF_max"] / p["Rg"]) * 1e3
    mes_reemplazo = (s0 - s_min) / m
    print(f"\nEtapa B – S = {s0} − {m}·t  (R² = {p['R2']})")
    print(f"  Pérdida: {m:.3f} mV/mes ({m / 10 * 100:.2f} % de 10 mV por mes)")
    print(f"  S_min = 0.21 V / 31 = {s_min:.3f} mV  →  mes de reemplazo {mes_reemplazo:.1f}")

    filas = leer("caso95_alarma.csv")
    s_ok = min(float(f["S_mV"]) for f in filas if float(f["t_alarma_s"]) == 0)
    tol = (10 - s_ok) / 10
    print(f"\nEtapa C – último S sin alarma en el caso 95: {s_ok} mV")
    print(f"  Pérdida tolerada: {tol * 100:.1f} %  (teórica con FiO2 mín. 35 %: {(1 - 30 / 35) * 100:.1f} %)")
    for s_cal, txt in ((10, "celda nueva"), (8.41, "mes 12"), (7.6, "umbral de reemplazo")):
        print(f"  Intervalo máximo calibrando con S = {s_cal:>5} mV ({txt}): {s_cal * tol / m:.1f} meses")
    s_reemplazo = s_min + 6 * m
    print(f"\nCriterio de reemplazo (S_min + 6 meses de pérdida): S ≤ {s_reemplazo:.2f} mV"
          f"  →  mes {(s0 - s_reemplazo) / m:.1f};  RF necesario {(0.21 / (s_reemplazo / 1e3) - 1) * RG / 1e3:.1f} kΩ")


if __name__ == "__main__":
    main()
