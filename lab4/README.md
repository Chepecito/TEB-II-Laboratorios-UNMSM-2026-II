# TEB II – Laboratorio 4: Verificación del sistema de alarmas de un monitor de O₂ mediante simulación

Taller de Equipos Biomédicos II · Escuela Profesional de Ingeniería Biomédica · UNMSM

Se modela en LTspice el canal de medición de oxígeno del Laboratorio 3 (celda galvánica + amplificador no inversor) y se le agregan las dos alarmas del monitor: una alarma fisiológica de **FiO₂ baja** (umbral de 30 %) y una alarma técnica de **lectura fuera de rango** (≈ 109 %). Con el modelo se estudia cómo el offset del amplificador desplaza el punto real de activación, qué ocurre con una señal clínica real (caso 95 de VitalDB) y qué fallas del equipo detecta o deja pasar el sistema de alarmas.

## Objetivos

- Verificar en simulación la respuesta del canal de medición y compararla con el teórico y con las mediciones de banco del Laboratorio 3 (Etapa A).
- Determinar cómo el offset de entrada (V_OS) del amplificador desplaza el punto de activación de la alarma de FiO₂ baja, con una rampa de FiO₂ y con el registro real de una cirugía (Etapa B).
- Simular cinco fallas del equipo y comprobar cuáles detecta el sistema de alarmas (Etapa C).
- Proponer rutinas de mantenimiento que detecten las fallas que las alarmas no ven.

## Fundamento en breve

| Concepto | Expresión |
|---|---|
| Celda simulada (B1) | V_celda = FiO₂ · 0,01 / 21 → 10 mV en aire |
| Amplificador U1 (TP2) | G = 1 + Rf / Rg = 1 + 20 k / 1 k = 21 → TP2 = FiO₂ · 10 mV + 21 · V_OS |
| Lectura del monitor | FiO₂ indicada = TP2 × 100 |
| Umbral de U2 (FiO₂ baja) | V_ref = 12 · 1 k / (39 k + 1 k) = 0,300 V (30 %); se activa si TP2 < V_ref |
| Umbral de U3 (técnica) | V_ref = 12 · 1 k / (10 k + 1 k) ≈ 1,09 V (109 %); se activa si TP2 > V_ref |
| Punto real de activación | FiO₂_act = (300 − 21 · V_OS[mV]) / 10 = 30 − 2,1 · V_OS[mV] |

Cada milivoltio de offset mueve el punto de activación 2,1 puntos de FiO₂ en sentido contrario a su signo. Como los umbrales son fijos y dependen de VCC, el offset, la sensibilidad de la celda y la alimentación afectan directamente a la seguridad del monitor. La norma IEC 60601-1-8 clasifica las alarmas en fisiológicas y técnicas y les asigna prioridad; una alarma de FiO₂ baja en una máquina de anestesia es de **prioridad alta**.

## Estructura

```
data/tp2_etapa_a.csv                     TP2 teórico, simulado (VOS = 0 y VOS del grupo) y de banco (Tabla 1)
data/alarma_vos.csv                      Punto de activación en la rampa y tiempos en el caso 95 según VOS (Tabla 2)
data/fallas.csv                          Lecturas y estado de las alarmas sin falla y con F1–F5 (Tabla 3)
analysis.py                              Umbrales, diferencias banco–simulación, FiO₂_act teórico y efecto de las fallas
simulacion/                              Esquemáticos, netlist, registros y formas de onda de LTspice, y caso95_fio2.txt
docs/informe/informe_laboratorio_4.pdf   Informe final del grupo
```

### Archivos de simulación (LTspice)

Los archivos de LTspice están en [`simulacion/`](simulacion) (copia también en la [carpeta compartida de Google Drive](https://drive.google.com/drive/folders/1KIZdNfS-zjT0WffzV83xNGxfBHWHqcwZ?usp=drive_link)). Cada esquemático guarda la última condición simulada; para obtener las demás filas de las tablas se cambian a mano los valores de V_OS, V1, B1, VCC, Rf o Rg.

| Archivo | Contenido (último estado guardado) |
|---|---|
| `LAB4_TBII_ETAPA A.asc` (+ `.log`, `.raw`, `.op.raw`) | Monitor completo con V1 = caso 95 (`PWL file=caso95_fio2.txt`), V_OS = +15 mV, VCC = 12 V, `.tran 0 3600 0 1` |
| `LAB4_TBII_ETAPA B.asc` | Igual que el anterior con V_OS = −15 mV |
| `LAB4_TBII_ETAPA C.asc` (+ `.net`, `.log`, `.raw`, `.op.raw`) | Etapa C de fallas: V1 = 100 % (DC), celda agotada (B1 = V(fio2)·0,005/21) y VCC = 9 V |
| `LAB4_TBII.asc` (+ `.log`, `.raw`) | Archivo de prueba inicial (esquemático vacío) |
| `caso95_fio2.txt` | Registro de FiO₂ del caso 95 de VitalDB (504 muestras, una cada 7 s); debe estar en la misma carpeta que los `.asc` |

Para reproducir un resultado, abre el `.asc` en LTspice con `caso95_fio2.txt` en la misma carpeta, ajusta los valores de la condición que quieras y ejecuta la simulación.

## Modelo en LTspice

| Elemento | Función |
|---|---|
| V1 | Fija la FiO₂ en el nodo `fio2` (1 V = 1 %): barrido DC, rampa PWL o registro del caso 95 |
| B1 | Celda galvánica: V = V(fio2) · 0,01 / 21 |
| VOS | Fuente en serie con la entrada no inversora de U1 (offset del op-amp) |
| U1 | Amplificador no inversor, Rg = 1 kΩ, Rf = 20 kΩ (G = 21). Salida = TP2 |
| U2 | Comparador de FiO₂ baja: TP2 contra 0,300 V (divisor 39 kΩ / 1 kΩ desde 12 V), sin histéresis. Salida `alarma_baja` |
| U3 | Comparador técnico: TP2 contra 1,09 V (divisor 10 kΩ / 1 kΩ desde 12 V) |
| Op-amps | `UniversalOpAmp2` con parámetros por defecto (Avol = 1 Meg, GBW = 10 MHz, Vos = 0), alimentados con ±12 V |

**Software:** LTspice 26.1.1 (Windows) y Python 3.13 (NumPy, Matplotlib) para el diagrama de bloques y la gráfica de FiO₂_act frente a V_OS. El V_OS del grupo, **+0,71 mV**, sale del offset medido en el banco del Laboratorio 3 (15 mV en TP2 / 21).

## Procedimiento

1. **Etapa A – Canal de medición.** `.dc V1 0 100 1` con `.step param vos list 0 0.7142857m`. Se lee TP2 a 0, 21 y 100 % y se compara con el teórico y con el banco.
2. **Etapa B – Rampa.** V1 = `PWL(0 100 450 10)` (de 100 a 10 % en 450 s), `.tran 0 450 0 0.1`, con V_OS = −15, −3, 0, +0,71, +3 y +15 mV (valores típico y máximo del TL084N). El punto de activación se mide con `.meas TRAN FiO2_act FIND V(fio2) WHEN V(alarma_baja)=0 RISE=1`.
3. **Etapa B – Caso 95.** V1 lee `caso95_fio2.txt` (504 muestras de FiO₂, una cada 7 s; 3600 s simulados, paso máximo 1 s). Se miden el instante de la primera activación (`t_primera`) y el tiempo total en alarma (`t_en_alarma`, con INTEG).
4. **Etapa C – Fallas.** `.dc V1 list 21 25 100` con `.step param falla 0 5 1` y `table()` para pasar del circuito nominal a las fallas F1–F5.

## Resultados

Datos en [`data/`](data). Resultados reproducidos con `analysis.py`:

```bash
python analysis.py
```

### Etapa A – Canal de medición (TP2)

| FiO₂ | Teórico | Simulado V_OS = 0 | Simulado V_OS del grupo | Banco (Lab. 3) | Banco − teórico | Parte que explica el offset |
|---|---|---|---|---|---|---|
| 0 % | 0,000 V | 0,000000 V | 0,015000 V | 0,015 V | +15 mV | 100 % |
| 21 % | 0,210 V | 0,209996 V | 0,224996 V | 0,259 V | +49 mV | 31 % |
| 100 % | 1,000 V | 0,999981 V | 1,014981 V | 1,181 V | +181 mV | 8 % |

### Etapa B – Offset y punto de activación de la alarma de FiO₂ baja

| V_OS | FiO₂_act teórico | FiO₂_act simulado (rampa) | Caso 95: primera activación | Caso 95: tiempo en alarma |
|---|---|---|---|---|
| −15 mV | 61,5 % | 61,50 % | 675,51 s | 2490,72 s |
| −3 mV | 36,3 % | 36,30 % | 1544,91 s | 1586,21 s |
| 0 | 30,0 % | 30,00 % | no se activa | 0 |
| +0,71 mV (grupo) | 28,5 % | 28,50 % | no se activa | 0 |
| +3 mV | 23,7 % | 23,70 % | no se activa | 0 |
| +15 mV | −1,5 % | no se activa | no se activa | 0 |

La diferencia entre simulado y teórico fue de −0,0015 puntos en todos los casos (equivale a unos 7,5 ms de retardo de U2 en la rampa).

### Etapa C – Fallas

| Condición | Lectura a 21 % / 100 % | Alarma FiO₂ baja (21 / 25 / 100 %) | Alarma técnica (21 / 25 / 100 %) | ¿Se detecta? |
|---|---|---|---|---|
| Sin falla | 21,00 / 100,00 % | Sí / Sí / No | No / No / No | — |
| F1 – Celda desconectada | 0 / 0 % | Sí / Sí / **Sí** | No / No / No | Sí (alarma de FiO₂ baja permanente) |
| F2 – Celda agotada (sensibilidad / 2) | 10,50 / 50,00 % | Sí / Sí / No | No / No / No | **No** |
| F3 – Rf abierta | 1200 / 1200 % | **No / No** / No | **Sí / Sí / Sí** | Sí (técnica), pero se pierde la alarma de hipoxia |
| F4 – Rg abierta (G = 1) | 1,00 / 4,76 % | Sí / Sí / **Sí** | No / No / No | Sí (como F1) |
| F5 – VCC = 9 V | 21,00 / 100,00 % | Sí / **No** / No | No / No / **Sí** | Solo de forma indirecta y engañosa |

**Lo que se observó:**

- **El modelo reproduce el canal ideal.** Sin offset, TP2 difiere del teórico en menos de 0,02 mV.
- **El offset explica solo parte de la diferencia con el banco.** Con el V_OS del grupo, la simulación explica toda la diferencia a 0 %, pero solo 15 de los 49 mV a 21 % y 15 de los 181 mV a 100 %. El resto es un error de sensibilidad de la celda simulada en el banco (≈ 1,16×: R2 = 213,9 Ω, pendiente del DAC y ganancia real de 21,24), que solo corrige una calibración de dos puntos.
- **El punto de activación sigue exactamente FiO₂_act = 30 − 2,1 · V_OS.** Con el offset típico del TL084N (±3 mV) queda entre 23,7 y 36,3 %. Con el máximo (±15 mV) va de 61,5 % a un valor inalcanzable (−1,5 %): con +15 mV la alarma no se activaría ni con 0 % de O₂.
- **Con el caso 95, un offset negativo produce alarmas falsas.** La FiO₂ real nunca bajó de 35 %. Con −15 mV la alarma se activó a los 11,3 min, durante la bajada desde la preoxigenación, y siguió activa todo el mantenimiento (69 % de la hora simulada). Con −3 mV se activó a los 25,7 min, ya en el mantenimiento.
- **Sin histéresis, la alarma rebota.** Con −3 mV la FiO₂ osciló entre 36 y 37 %, alrededor del umbral real de 36,3 %, y la alarma se desactivó y reactivó dos veces (cerca de los 1550 y 2020 s). Una histéresis de ±1 punto (unos 20 mV, con una resistencia de ≈ 1,2 MΩ de la salida de U2 al nodo `vref_baja`) lo evitaría.
- **Un offset positivo no da alarmas durante la cirugía, pero retrasa una alarma verdadera**, lo que es más peligroso.
- **El sistema detecta F1, F3 y F4, pero no F2.** La celda agotada da lecturas bajas pero creíbles; en una cirugía real, la mitad de una FiO₂ de mantenimiento quedaría bajo 30 % y daría alarmas falsas. Con F3 la alarma técnica se activa, pero mientras dure el monitor no puede advertir una mezcla hipóxica.
- **F5 desplaza los dos umbrales.** Con VCC = 9 V, U2 pasa a 22,5 % y U3 a 81,8 %: la alarma de FiO₂ baja deja de activarse a 25 % y la técnica se activa a 100 % con una lectura correcta, sin una causa visible.

**Conclusión.** Como los umbrales son fijos y dependen de VCC, la seguridad del monitor depende del mantenimiento. La calibración con aire y O₂ al 100 % y la prueba funcional de la alarma de O₂ bajo antes de cada uso (recomendación de la ASA) detectarían el offset, la celda agotada y la caída de la fuente, que el sistema de alarmas por sí solo no garantiza. Comparar el límite con la lectura ya calibrada (digitalizando TP2), usar un amplificador de autocero como el OPA333 (10 µV máx.) o vigilar la sensibilidad de la celda en cada calibración con aire (rechazarla si cae por debajo de ~0,7 de la de una celda nueva) eliminarían estos puntos débiles.

## Referencias

- American Society of Anesthesiologists. (2008). *Recommendations for pre-anesthesia checkout procedures*. ASA Committee on Equipment and Facilities.
- Dorsch, J. A., y Dorsch, S. E. (2008). *Understanding Anesthesia Equipment* (5.ª ed.). Lippincott Williams & Wilkins.
- Franco, S. (2015). *Design with Operational Amplifiers and Analog Integrated Circuits* (4.ª ed.). McGraw-Hill Education.
- Garg, R., y Gupta, R. C. (2013). Analysis of oxygen, anaesthesia agent and flows in anaesthesia machine. *Indian Journal of Anaesthesia, 57*(5), 481–488.
- Hamilton Medical. (s. f.). *HAMILTON-G5: Technical specifications*.
- International Electrotechnical Commission. (2020). *IEC 60601-1-8:2006+AMD1:2012+AMD2:2020 – Alarm systems in medical electrical equipment*.
- International Organization for Standardization. (2018). *ISO 80601-2-55:2018 – Respiratory gas monitors*.
- Lee, H.-C., et al. (2022). VitalDB, a high-fidelity multi-parameter vital signs database in surgical patients. *Scientific Data, 9*, 279.
- Meriläinen, P. T. (1988). A fast differential paramagnetic O₂-sensor. *International Journal of Clinical Monitoring and Computing, 5*(3), 187–195.
- Michels, E. A. M., et al. (2025). Alarm fatigue in healthcare: A scoping review of definitions, influencing factors, and mitigation strategies. *BMC Nursing, 24*, 664. https://doi.org/10.1186/s12912-025-03369-2
- Pino, R. M. (Ed.). (2022). *Clinical Anesthesia Procedures of the Massachusetts General Hospital* (10.ª ed.). Wolters Kluwer.
- Texas Instruments. *TL08xx JFET-input operational amplifiers* (SLOS081) – Hoja de datos.
- Texas Instruments. (2015). *OPAx333 1.8-V, microPower, CMOS operational amplifiers, zero-drift series* (SBOS351E) – Hoja de datos.
- Walker, I. (s. f.). *Solving top comparator challenges: Chatter* (SSZT122). Texas Instruments.
- Webster, J. G., y Nimunkar, A. J. (Eds.). (2020). *Medical Instrumentation: Application and Design* (5.ª ed.). John Wiley & Sons.
