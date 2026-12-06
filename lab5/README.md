# TEB II – Laboratorio 5: Mantenimiento preventivo y predictivo de un monitor de O₂ mediante simulación

Taller de Equipos Biomédicos II · Escuela Profesional de Ingeniería Biomédica · UNMSM

Sobre el modelo de LTspice del Laboratorio 4 (celda galvánica, amplificador U1 y comparadores de alarma de **FiO₂ baja**, 30 %, y **técnica**, 109 %) se aplica una rutina de **mantenimiento preventivo** a cuatro equipos con fallas distintas y un análisis de **mantenimiento predictivo** de la celda de O₂. Con ambos resultados y el registro real de una cirugía (caso 95 de VitalDB) se propone un plan de mantenimiento para el monitor.

## Objetivos

- Ejecutar un protocolo de verificación de desempeño (P1–P5), identificar el bloque responsable de cada no conformidad y comprobar la acción correctiva (Etapa A).
- Estimar, a partir del registro histórico de la celda de O₂, el momento en que debe reemplazarse (Etapa B).
- Determinar el intervalo máximo entre calibraciones que evita alarmas falsas durante una cirugía real (Etapa C).

## Fundamento en breve

| Concepto | Expresión |
|---|---|
| Celda (B1) | TP1 = FiO₂ · S / 21 → S voltios en aire (S = 10 mV en una celda nueva) |
| Lectura del monitor | Lectura (%) = 100 · (1 + RF / Rg) · (FiO₂ · S / 21 + V_OS), con Rg = 1 kΩ |
| Calibración de ganancia | G · S = 0,21 V, con RF ajustable de 15 a 30 kΩ (G de 16 a 31) |
| Señal mínima calibrable | S_mín = 0,21 V / 31 = 6,774 mV |
| Umbrales de alarma | FiO₂ baja: VCC / 40 = 0,300 V (30 %) · Técnica: VCC / 11 = 1,09 V (109 %) |
| Sin recalibrar | Lectura = FiO₂ · S / S_cal → alarma si S < 30 · S_cal / FiO₂ |

La calibración en un punto corrige un error de ganancia, pero no un offset; por eso la verificación usa dos puntos (aire y O₂ al 100 %). Como los umbrales dependen de VCC, una fuente baja desplaza las alarmas sin cambiar la lectura.

## Estructura

```
data/equipos.csv                         Parámetros de los equipos 1–4 y corregidos, y resultados del protocolo P1–P5 (Tabla 1)
data/celda_tendencia.csv                 Recta ajustada a la señal de la celda y comprobación con S_mín (Tabla 2)
data/caso95_alarma.csv                   Tiempo en alarma de FiO₂ baja en el caso 95 según S (Tabla 3)
analysis.py                              Modelo del monitor, S_mín, mes de reemplazo, pérdida tolerada e intervalo de calibración
simulacion/                              Netlists de LTspice (.cir), caso95_fio2.txt, modelo_monitor.py y figuras/
docs/informe/informe_laboratorio_5.pdf   Informe final del grupo
```

### Archivos de simulación (LTspice)

Las netlists y el resto de archivos de simulación están en [`simulacion/`](simulacion) (copia también en la [carpeta compartida de Google Drive](https://drive.google.com/drive/folders/1C7Z7gISqL7gWXq5HmuLnZv3TplGaSxvB?usp=drive_link)):

| Archivo | Contenido |
|---|---|
| `etapaA_verificacion.cir` | Etapa A: equipos 1–4 y corregidos, con `.meas` de P1–P5 |
| `etapaB_celda.cir` | Etapa B: lectura en aire con S = S_mín y S_mín − 0,3 mV (RF = 30 kΩ) |
| `etapaC_caso95.cir` | Etapa C, paso 2: S = 10; 9,5; 9; 8,5 y 8 mV; tiempo en alarma |
| `etapaC_busqueda_umbral.cir` | Etapa C, paso 3: S de 8,95 a 8,55 mV en pasos de 0,05 mV |
| `caso95_fio2.txt` | Registro de FiO₂ del caso 95 (fuente PWL; debe estar junto a las `.cir` de la Etapa C) |
| `modelo_monitor.py` | Modelo numérico equivalente del monitor en Python |
| `figuras/` | Gráficas del informe (esquemático, diagrama de bloques y resultados de las etapas A, B y C) |

Las netlists `.cir` se abren y simulan directamente en LTspice; los resultados de las `.meas` aparecen en *View > SPICE Error Log*. Las de la Etapa C necesitan `caso95_fio2.txt` en la misma carpeta.

## Modelo y configuración de la simulación

El modelo parte del esquemático del Laboratorio 4. S, V_OS, RF y VCC se declaran como `.param`, y U1, U2 y U3 usan `UniversalOpAmp2` con parámetros por defecto. Nodos: `fio2`, `tp1`, `tp2` (lectura / 100), `ref_baja`, `ref_tec`, `alarma_baja` y `alarma_tec`.

| Etapa | Configuración |
|---|---|
| A – Verificación | `.dc V1 0 110 0.5` con `.step param EQ 1 7 1`; `table()` asigna S, V_OS, VCC y RF a cada equipo. `.meas DC` de la lectura a 21 y 100 %, de `alarma_baja` a 25 y 35 %, de `alarma_tec` a 100 % y de V(vcc), V(vee) |
| B – Tendencia de la celda | RF = 30 kΩ, `.step param S list 6.774m 6.474m`, `.meas DC lectura_aire FIND V(tp2)*100 AT 21` |
| C – Intervalo de calibración | `V1 fio2 0 PWL file=caso95_fio2.txt`, `.tran 0 3600 0 1`, RF = 20 kΩ, VCC = 12 V, V_OS = 0; `.step param S list 10m 9.5m 9m 8.5m 8m` y luego de 8,95 a 8,55 mV; `.meas TRAN t_alarma INTEG u(V(alarma_baja))` |

**Protocolo de verificación:** P1 = tensiones de alimentación (±12 V); P2 = lectura a 21 %; P3 = lectura a 100 %; P4 = alarma de FiO₂ baja activa a 25 % e inactiva a 35 %; P5 = alarma técnica inactiva a 100 %.

## Resultados

Datos en [`data/`](data). Resultados reproducidos con `analysis.py` (el modelo analítico coincide con LTspice en todos los equipos):

```bash
python analysis.py
```

### Etapa A – Verificación de desempeño

| Equipo | Falla simulada | P1 | P2 (21 %) | P3 (100 %) | P4 (25 / 35 %) | P5 | Acción correctiva |
|---|---|---|---|---|---|---|---|
| 1 | — | C | 21,00 % C | 100,0 % C | Act. / Inact. C | Inactiva C | No requiere |
| 2 | Celda degradada, S = 8,4 mV | C | 17,64 % **NC** | 84,00 % **NC** | Act. / Act. **NC** | Inactiva C | Calibración de ganancia (RF = 24 kΩ) |
| 3 | Fuente baja, VCC = 11,4 V | **NC** | 21,00 % C | 100,0 % C | Act. / Inact. C | Inactiva C | Ajuste de la fuente a 12 V |
| 4 | Offset de U1, V_OS = 20 mV | C | 63,00 % **NC** | 142,0 % **NC** | Inact. / Inact. **NC** | Activa **NC** | Reemplazo de U1 |

Después de cada acción correctiva, los equipos 2, 3 y 4 cumplen todos los ítems.

### Etapa B – Tendencia de la celda

| Parámetro | Valor |
|---|---|
| Recta ajustada | S = 10,005 − 0,1341 · t (mV, meses; R² = 0,9986) |
| Pérdida de señal | 0,134 mV/mes (1,34 % de la señal inicial por mes; IC 95 %: 0,128–0,140) |
| S_mín | 6,774 mV (= 0,21 V / 31) |
| Mes estimado de reemplazo | 24,1 (intervalo 23,1–25,2 según el IC de la pendiente) |
| Lectura en aire con S = S_mín (RF = 30 kΩ) | 21,00 % |
| Lectura en aire con S = S_mín − 0,3 mV | 20,07 % → la celda ya no se puede calibrar |

### Etapa C – Intervalo de calibración (caso 95 sin recalibrar)

| S (mV) | 10 | 9,5 | 9 | 8,60 | 8,55 | 8,5 | 8 |
|---|---|---|---|---|---|---|---|
| Tiempo en alarma (s) | 0 | 0 | 0 | 0 | 910 | 926 | 1804 |

| Parámetro | Valor |
|---|---|
| Pérdida tolerada entre calibraciones | 14 % (S de 10 a 8,60 mV; límite teórico 1 − 30/35 = 14,3 %) |
| Intervalo máximo entre calibraciones | 10,4 meses con celda nueva; 8,8 meses al mes 12; 7,9 meses con S = 7,6 mV |

### Plan de mantenimiento propuesto

| Actividad | Frecuencia / criterio |
|---|---|
| Verificación de desempeño (P1–P5) | Cada 6 meses, y después de cualquier reparación o cambio de celda; registrar S en aire |
| Calibración de ganancia | Cada 6 meses como máximo (por debajo del peor caso de 7,9 meses) |
| Comprobación por el usuario | Antes del primer caso del día: lectura de 21 % en aire y alarma de O₂ bajo funcionando |
| Reemplazo de la celda | Cuando S en aire ≤ 7,6 mV (S_mín + 6 meses de pérdida; RF ≥ 26,6 kΩ), hacia el mes 18; o si no calibra a 21 %, si la pendiente se acelera o si la respuesta se vuelve lenta |

**Lo que se observó:**

- **Cada falla deja un patrón distinto en el protocolo.** La celda degradada (equipo 2) da un error proporcional: todas las lecturas valen 0,84 veces la FiO₂. La fuente baja (equipo 3) solo la detecta P1 y baja el umbral real de la alarma a 28,5 % (y el de la técnica a 103,6 %). El offset de U1 (equipo 4) suma 21 × 20 mV = 0,42 V, es decir, 42 puntos a todas las lecturas.
- **La calibración de ganancia no corrige un offset.** Para leer 21 % en aire, el equipo 4 necesitaría RF = 6 kΩ, fuera del rango de 15–30 kΩ, y aun así leería 47,3 % a 100 %. El ítem decisivo es P3, el segundo punto de verificación.
- **Sin el ítem P1 el equipo 3 se habría declarado conforme** con una alarma 1,5 puntos más permisiva: una mezcla de 28,5–30 % de O₂ no daría aviso.
- **La celda deja de poder calibrarse hacia el mes 24.** La simulación lo confirmó (21,00 % con S_mín y 20,07 % con 0,3 mV menos). La extrapolación supone una pérdida lineal y duplica el rango de los datos (12 meses), así que es una cota optimista: al final de la vida útil la pérdida tiende a acelerarse y la falla puede ser abrupta.
- **Sin recalibrar, el caso 95 da alarmas falsas desde S = 8,55 mV.** Como la tolerancia es relativa a S_cal y la pérdida de la celda es absoluta, el intervalo seguro se acorta a medida que la celda envejece.
- **El caso 95 es favorable** (FiO₂ mínima de 35 %). Con un mantenimiento a 32 % de O₂ solo se tolerarían 6 % de pérdida, unos 4,5 meses con la celda nueva.
- **La celda de la guía pierde unos 16 % por año**, frente a menos de 5 % por año que declara, por ejemplo, el SGX-AOX: conviene basar el plan en la tendencia medida y no solo en el dato del fabricante.

**Conclusión.** El protocolo P1–P5 distingue los tres modos de falla y las acciones correctivas devuelven el cumplimiento de todos los ítems; la verificación en un segundo punto (100 %) y de la fuente (P1) es indispensable. Combinando el mantenimiento preventivo y el predictivo se obtiene un plan concreto: verificación y calibración cada 6 meses, comprobación diaria en aire por el usuario y reemplazo de la celda cuando S ≤ 7,6 mV (hacia el mes 18), antes de que sea incalibrable o provoque alarmas falsas en el quirófano.

## Referencias

- Analytical Industries Inc. (s. f.). *Electrochemical galvanic oxygen sensor (percentage range): Fact sheet*.
- Anesthesia Patient Safety Foundation. (s. f.). Features of modern anesthesia machines. *APSF Newsletter*. https://www.apsf.org/article/features-of-modern-anesthesia-machines/
- Dorsch, J. A., y Dorsch, S. E. (2008). *Understanding Anesthesia Equipment* (5.ª ed.). Lippincott Williams & Wilkins.
- Fennigkoh, L., y Smith, B. (1989). Clinical equipment management. *JCAHO Plant, Technology and Safety Management Series, 2*, 5–14.
- Food and Drug Administration. (1993). *Anesthesia apparatus checkout recommendations, 1993*. FDA.
- Honeywell. (s. f.). *OOI EnviteC medical oxygen sensors* [Especificaciones técnicas].
- International Organization for Standardization. (2018). *ISO 80601-2-55:2018 – Respiratory gas monitors*.
- Lee, H.-C., et al. (2022). VitalDB, a high-fidelity multi-parameter vital signs database in surgical patients. *Scientific Data, 9*, 279.
- Maxtec. (s. f.-a). *Max-250 oxygen sensor* [Especificaciones técnicas].
- Maxtec. (s. f.-b). *OM-25ME oxygen analyzer: Operating manual*. Maxtec LLC.
- Organización Mundial de la Salud. (2012). *Introducción al programa de mantenimiento de equipos médicos*. OMS.
- Respiratory Therapy. (s. f.). *Salaera offers oxygen sensors for medical ventilators and monitors*.
- SGX Sensortech. (s. f.). *SGX-AOX oxygen sensor (0–100 %)* [Hoja de datos].
- Warburton, P. R. (2000). *Method for determining exhaustion of an electrochemical gas sensor* (Patente de EE. UU. n.º 6,096,186). Industrial Scientific Corporation.
