# Taller de Equipos Biomédicos II – UNMSM 2026-II

Escuela Profesional de Ingeniería Biomédica · Universidad Nacional Mayor de San Marcos

## Sobre este repositorio

Este repositorio reunirá todos los laboratorios del curso **Taller de Equipos Biomédicos II**. Cada práctica tendrá su propia carpeta con el firmware, los datos medidos, los scripts de análisis y la documentación (esquemáticos, diagramas y resultados), para que todo el trabajo del ciclo quede en un solo lugar y sea fácil de revisar y reproducir. Los laboratorios se irán agregando a medida que se desarrollen.

## Laboratorios

| N.º | Tema | Carpeta | Estado |
|---|---|---|---|
| 1 | Generación y calibración de una señal analógica con ESP32 (DAC y PWM filtrado) | [`lab1`](lab1) | En curso |
| 2 | Caracterización de un sensor de presión manométrica con la Ley de Boyle (MPS20N0040D-D + HX710B + ESP32) | [`lab2`](lab2) | Completado |
| 3 | Canal de medición de oxígeno de una máquina de anestesia (celda de O₂ simulada con ESP32 y amplificador TL084N) | [`lab3`](lab3) | Completado |
| 4 | Verificación del sistema de alarmas de un monitor de O₂ mediante simulación (LTspice: offset, caso clínico real y fallas) | [`lab4`](lab4) | Completado |
| 5 | Mantenimiento preventivo y predictivo de un monitor de O₂ mediante simulación (LTspice: protocolo de verificación, tendencia de la celda e intervalo de calibración) | [`lab5`](lab5) | Completado |
| 6 | Verificación de la descarga de un desfibrilador monofásico mediante simulación (LTspice: energía entregada, impedancia del paciente y estado de tres equipos) | [`lab6`](lab6) | Completado |

## Organización de cada laboratorio

```
firmware/    Código para el microcontrolador
data/        Datos medidos (CSV)
docs/        Esquemáticos, diagramas y gráficas de resultados
hardware/    Proyectos de KiCad
analysis.py  Procesamiento de datos y gráficas
README.md    Objetivos, fundamento, procedimiento y resultados de la práctica
```
