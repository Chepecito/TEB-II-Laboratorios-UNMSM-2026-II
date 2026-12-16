# Laboratorio 6 — Verificación de la descarga de un desfibrilador monofásico mediante simulación

Taller de Equipos Biomédicos II — Escuela Profesional de Ingeniería Biomédica, UNMSM (2026-II)
Grupo par (12:00–14:00): Osorio Geldres, Quiroz Loli, Rengifo Bobadilla, Robles Ortiz y Silupú Jibaja.

Parámetros del grupo: código de quien sube el informe 23190388, d = 8, **C1 = 38 µF**.
Modelo de la guía: S1 (Ron = 10 mΩ, Roff = 1 GΩ, umbral 0.5 V, cierra en t = 1 ms), Rint = 10 Ω, L1 = 50 mH, RL = 50 Ω (salvo en la Etapa B), análisis transitorio de 0 a 40 ms con paso máximo de 1 µs.

## Contenido

```
lab6/
├── README.md
├── docs/informe/informe_laboratorio_6.pdf   Informe final del grupo
├── simulacion/
│   ├── Lab6_EtapaA.asc          Etapa A: pasos A1 y A3 (50, 100, 200 y 360 J) sobre 50 Ω
│   ├── Lab6_EtapaA4_360J.asc    Paso A4: descarga a 360 J con el V0 corregido
│   ├── Lab6_EtapaB.asc          Etapa B: barrido de RL de 25 a 175 Ω con el selector en 200 J
│   ├── Lab6_EtapaC.asc          Etapa C: verificación de los tres equipos
│   └── registros/               Registros de mediciones (.log) de cada simulación
├── codigo/
│   ├── Lab6_graficaB3.py              Gráfica de Ipico y Eent en función de RL (paso B3, Figura 22)
│   ├── Lab6_figuras_marco_teorico.py  Figuras 3, 4 y 7 del marco teórico
│   └── Lab6_figuras_analisis.py       Figuras 28, 29 y 30 (análisis complementario y cuestionario)
└── figuras/                     Figuras propias del informe, con su número de figura
```

## Cómo reproducir los resultados

1. Abrir cada archivo `.asc` en LTspice (se usó la versión 26.1.1 para Windows) y ejecutar con **Run**.
2. Leer los resultados en **View > SPICE Error Log**. Los comandos `.meas` de cada esquemático calculan Ipico, Vpico, Imín, T10, Eent, V0, Ealm y el error; sus resultados son los archivos de `simulacion/registros/`.
3. Para regenerar las figuras: `pip install numpy matplotlib` y, desde la carpeta `codigo/`, ejecutar `python Lab6_graficaB3.py` (y los otros dos scripts). Las imágenes se guardan en `figuras/`.

Casos de cada etapa (directivas `.step`):

- Etapa A: `.step param paso list 1 3` y `.step param E list 50 100 200 360`; `.param V0=sqrt(2*E/C*if(paso==3,(RLp+Rip)/RLp,1))`. Los pasos 1, 3, 5 y 7 del registro son el paso A1 y los pasos 2, 4, 6 y 8, el paso A3.
- Etapa B: `.step param RLv list 25 50 75 100 125 150 175`, con V0 = 3554.09 V.
- Etapa C: `.step param eq list 1 2 3` con `.param kC=if(eq==2,0.9,1) Ri=if(eq==3,25,10)` (equipo 2: 0.9 × C1; equipo 3: Rint = 25 Ω).

## Figuras incluidas

| Archivo | Figura del informe |
|---|---|
| Fig03_diagrama_bloques.png | 3. Diagrama de bloques del desfibrilador |
| Fig04_amortiguamiento_RLC.png | 4. Corriente de descarga para cuatro valores de R |
| Fig07_esquema_verificacion.png | 7. Prueba de energía con un analizador |
| Fig08 a Fig10 | 8–10. Esquemáticos de las etapas A, B y C |
| Fig11, Fig13, Fig23 | 11, 13 y 23. Registros de mediciones de las etapas A, B y C |
| Fig12_A4_formas_onda_360J.png | 12. Corriente en RL y voltaje en P a 360 J (paso A4) |
| Fig14_EtapaB_corrientes.png | 14. Corriente en RL para las siete impedancias |
| Fig22_B3_Ipico_Eent_vs_RL.png | 22. Ipico y Eent en función de RL (paso B3) |
| Fig24_EtapaC_corrientes.png | 24. Corriente en RL de los tres equipos |
| Fig28_EtapaC_dictamen_sensibilidad.png | 28. Dictamen y sensibilidad de la Etapa C |
| Fig29_Lown_vs_BTE.png | 29. Onda de Lown frente a la onda bifásica exponencial truncada |
| Fig30_desarme.png | 30. Energía del capacitor cargado sin descargar |

Las fotografías de las Figuras 1, 2, 5 y 6 son de Wikimedia Commons y no se incluyen aquí; su autor y licencia figuran en el pie de cada figura y en las referencias del informe.
