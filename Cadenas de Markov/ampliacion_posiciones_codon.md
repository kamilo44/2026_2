# Posible ampliación: tasas por posición del codón

Archivo de trabajo para una posible ampliación de `Proyecto_Markov.ipynb`. **No está implementado.**

## Motivación

Con los dos conjuntos de datos, la tasa estimada baja con la profundidad de la calibración:

| Conjunto | Chimpancé (6,5 Ma) | Macaco (27 Ma) |
|---|---|---|
| MT-CYB | 0,0107 | 0,0047 |
| Mitocondria completa | 0,0070 | 0,0046 |

Las tasas están en sustituciones por sitio por Ma, por linaje.

Como consecuencia, los tiempos estimados dejando una especie fuera quedan comprimidos hacia el centro del rango, con errores del 18–31 %. La explicación propuesta en las conclusiones (punto 12) es una violación de (H5): los sitios no evolucionan todos a la misma velocidad. Los sitios rápidos se saturan pronto, y al mezclarlos con los lentos en una sola cadena, la tasa aparente cae con el tiempo (Ho et al., 2005). Esta ampliación la contrastaría directamente.

## Qué es un codón y por qué importa su posición

Un codón es un grupo de 3 bases consecutivas de un gen que codifica una proteína; cada codón indica un aminoácido. El código genético es redundante (64 codones para 20 aminoácidos):

- **1.ª posición:** la mayoría de los cambios alteran el aminoácido. Tasa intermedia.
- **2.ª posición:** casi todos los cambios alteran el aminoácido, y la selección los elimina. Es la posición más lenta.
- **3.ª posición:** muchos cambios son silenciosos, porque no alteran el aminoácido. Es la posición más rápida; en el ADN mitocondrial, del orden de 10 veces más rápida que la 2.ª.

## Diseño

1. **Separar el alineamiento de MT-CYB en tres subalineamientos.** El gen está en marco de lectura desde la primera base, así que basta con tomar los índices `0::3`, `1::3` y `2::3`. Antes hay que verificar que `L = 1141` sea compatible con el marco de lectura: 1141 = 3·380 + 1, así que la última base es la primera de un codón de terminación incompleto, y se descarta o se revisa.

   ```python
   pos = {k: {e: s[k::3] for e, s in datos["MT-CYB"].items()} for k in range(3)}
   ```

2. **Repetir con cada posición los pasos 1–4 de la sección 4.2:** conteos, suavizado de Laplace si hay ceros, $\hat D$, raíz $m$-ésima y matriz consenso. Se reutilizan `contar_cambios`, `matriz_m_pasos` y `raiz_un_paso` sin cambios.

3. **Calcular la tasa por linaje de cada posición y cada especie de calibración**, con la misma fórmula de la tabla de tasas de la sección 4.7.

4. **Opcional:** aplicar la prueba de Bowker por posición, para ver si la asimetría detectada con la mitocondria completa se concentra en la 3.ª posición.

## Qué se esperaría si la explicación es correcta

- **3.ª posición:** tasa mucho mayor; caída fuerte entre el chimpancé y el macaco; identidad cerca de $p_\infty$ a 27 Ma, es decir, cerca de la saturación. Probablemente aparezcan raíces problemáticas, por el problema de inmersión.
- **1.ª y 2.ª posición:** tasas bajas y casi constantes entre especies de calibración; tiempos dejando una especie fuera mucho más cerca de la recta $\hat t=t$.
- Si **las tres** posiciones muestran la misma caída relativa, la heterogeneidad de tasas por posición no es la explicación, y ganan peso las alternativas: errores en los tiempos de TimeTree o diferencias entre linajes, que la prueba de Bowker ya sugiere (sección 5.6).

## Advertencias

- **Muestras pequeñas.** Cada posición tiene unos 380 sitios. Con la 1.ª y la 2.ª habrá muchas celdas en cero, sobre todo frente al chimpancé, de modo que el suavizado de Laplace tendrá mucho peso. El bootstrap con generador suavizado (sección 4.7) es imprescindible para leer la precisión.
- **Mitocondria completa.** No se puede separar por posición directamente, porque incluye ARN ribosomales, ARN de transferencia, la región de control y genes en ambas hebras (ND6 está en la hebra opuesta). Haría falta la anotación del genoma de referencia (NC_012920) para extraer los 13 genes codificantes y su marco de lectura. Una alternativa más simple es separar en "codificante" frente a "no codificante".
- **Siguiente paso natural:** si las posiciones difieren, ajustar una mezcla de cadenas, con una matriz por clase de sitio y pesos según la proporción de sitios, y estimar el tiempo con la identidad esperada de la mezcla, $p(m)=\sum_k w_k\,p_k(m)$. Una mezcla de cadenas no es, en general, de la forma $P^m$ para una única $P$ (sección 3.9).

## Costo estimado

Los pasos 1–3 son unas 30 líneas, porque reutilizan las funciones existentes. Habría que agregar una subsección en Metodología (4.10), otra en Resultados (5.7) y actualizar los puntos 11 y 12 de las conclusiones.
