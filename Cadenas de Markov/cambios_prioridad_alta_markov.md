# Propuesta detallada de modificaciones de prioridad alta

## Proyecto de cadenas de Markov — Simulaciones Monte Carlo

Este documento conserva la numeración del listado original y reúne exclusivamente los 14 cambios clasificados como de prioridad alta. Cada propuesta describe la situación actual, la modificación concreta, su justificación y el resultado esperado. Los fragmentos de código son propuestas de implementación, no modificaciones ya integradas o probadas en el notebook.

## 1. Simulación Monte Carlo del árbol evolutivo

**Secciones afectadas: 4.6 y 5.2.**

### Cambio 3. Incorporar el error estándar Monte Carlo

**Prioridad: alta.**

**Situación actual:** se calcula la media de las identidades simuladas, pero no se cuantifica explícitamente la precisión de dicha aproximación Monte Carlo.

**Cambio propuesto:** para cada especie, calcular la media, la desviación estándar entre réplicas y el error estándar Monte Carlo:

$$
\bar p_R=\frac{1}{R}\sum_{r=1}^{R}\hat p_r,
\qquad s_R=\sqrt{\frac{1}{R-1}\sum_{r=1}^{R}(\hat p_r-\bar p_R)^2}.
$$

$$
EE_{\mathrm{MC}}=\frac{s_R}{\sqrt R}.
$$

Agregar un intervalo de confianza aproximado para la media simulada:

$$
\bar p_R\pm1.96\,EE_{\mathrm{MC}}.
$$

```python
media = np.mean(identidades)
desv = np.std(identidades, ddof=1)
error_mc = desv / np.sqrt(len(identidades))
ic_media = (media - 1.96 * error_mc,
            media + 1.96 * error_mc)
```

**Justificación:** la desviación estándar mide la variabilidad de las secuencias generadas bajo el modelo; el error estándar Monte Carlo mide la precisión con la que se aproxima su esperanza. Aumentar las réplicas reduce el segundo, pero no la variabilidad intrínseca del modelo. El intervalo normal es aproximado y presupone réplicas independientes y un tamaño suficiente.

**Resultado esperado:** determinar si las diferencias entre las medias teóricas y simuladas son compatibles con el error Monte Carlo.

### Cambio 4. Corregir la interpretación de los intervalos del 95%

**Prioridad: alta.**

**Situación actual:** los percentiles 2,5 y 97,5 de las identidades simuladas se presentan como intervalos de confianza.

**Cambio propuesto:** conservar los percentiles, pero denominarlos intervalos predictivos del 95% condicionados a la matriz calibrada. Mostrar separadamente el intervalo de confianza de la media Monte Carlo del cambio 3.

| Intervalo | Cálculo | Finalidad |
|---|---|---|
| Predictivo del 95% | Percentiles 2,5 y 97,5 de las réplicas | Evaluar la compatibilidad de una identidad observada con el modelo fijo |
| Confianza del 95% para la media Monte Carlo | $\bar p_R\pm1.96EE_{\mathrm{MC}}$ | Evaluar la precisión de la media simulada |

**Justificación:** los intervalos responden a preguntas distintas. El primero describe la variabilidad de nuevas secuencias; el segundo cuantifica el error de aproximación de la media.

**Resultado esperado:** conservar las comparaciones originales con una interpretación estadística correcta.

### Cambio 5. Validar la simulación con la distribución conjunta teórica

**Prioridad: alta.**

**Situación actual:** se comparan las secuencias simuladas con las reales, pero no se contrasta directamente la distribución conjunta simulada con la distribución teórica del modelo.

**Cambio propuesto:** calcular la distribución conjunta exacta de dos ramas de longitud $n$ que evolucionan independientemente desde un ancestro estacionario:

$$
F_n=(P^n)^\top\Pi P^n,\qquad \Pi=\operatorname{diag}(\pi).
$$

```python
def distribucion_conjunta(P, pi, n):
    P_n = np.linalg.matrix_power(P, n)
    return P_n.T @ np.diag(pi) @ P_n

F_sim = N_sim[e] / N_sim[e].sum()
F_teorica = distribucion_conjunta(
    P_consenso[d], pi_est[d], round(t / DT)
)
error_tv = 0.5 * np.abs(F_sim - F_teorica).sum()
```

Calcular la distancia de variación total:

$$
d_{TV}(F_{\mathrm{sim}},F_{\mathrm{teorica}})=\frac12\sum_{i,j}|F^{\mathrm{sim}}_{ij}-F^{\mathrm{teorica}}_{ij}|.
$$

| Validación | Pregunta |
|---|---|
| Simulado frente a teórico | ¿El algoritmo implementa correctamente el modelo? |
| Teórico frente a observado | ¿El modelo representa adecuadamente los datos reales? |

**Justificación:** una discrepancia respecto a los datos reales no necesariamente constituye un error de implementación. Es necesario separar ambas evaluaciones.

**Resultado esperado:** agregar una tabla por especie con identidad teórica, identidad simulada, error absoluto y distancia de variación total.

## 2. Bootstrap paramétrico y precisión de las matrices

**Secciones afectadas: 4.4, 4.7 y 5.5.**

### Cambio 8. Corregir la distribución generadora del bootstrap

**Prioridad: alta.**

**Situación actual:** `bootstrap_un_paso()` genera muestras usando `D = N / N.sum(axis=1, keepdims=True)`, mientras que la estimación original usa `matriz_m_pasos(N)`.

**Cambio propuesto:** utilizar la matriz estimada con el suavizado establecido por el informe como distribución generadora, y repetir el procedimiento de estimación en cada réplica.

```python
def bootstrap_un_paso(N, m):
    D = matriz_m_pasos(N)
    reps = []
    for _ in range(B):
        N_b = np.array([
            rng_boot.multinomial(n_i, D_i)
            for n_i, D_i in zip(N.sum(axis=1), D)
        ])
        P_b, _ = raiz_un_paso(matriz_m_pasos(N_b), m)
        reps.append(P_b)
    return np.array(reps)
```

Por ejemplo, para los conteos $(100,5,0,0)$, la distribución original es $(100/105,5/105,0,0)$ y la suavizada es $(101/109,6/109,1/109,1/109)$.

**Justificación:** una transición no observada no necesariamente es imposible. El bootstrap sin suavizado impide que aparezcan transiciones con conteos originalmente nulos, lo que puede subestimar su incertidumbre.

**Resultado esperado:** una caracterización más informativa de la incertidumbre de transiciones raras. El suavizado introduce una hipótesis adicional y no garantiza ausencia de sesgo; conviene conservar la versión original como análisis de sensibilidad.

### Cambio 12. Corregir el tratamiento de probabilidades iguales a cero en el CV

**Prioridad: alta.**

**Situación actual:** se divide la desviación estándar de las entradas bootstrap por su media. Si la media es cero, el CV no está definido. Además, excluir entradas nulas puede producir medianas calculadas sobre conjuntos distintos de transiciones.

**Cambio propuesto:** controlar explícitamente los denominadores nulos y reportar el número de transiciones utilizadas.

```python
media = reps.mean(axis=0)
desv = reps.std(axis=0, ddof=1)
cv_P = np.divide(
    desv, media,
    out=np.full_like(media, np.nan),
    where=media > 0
)
cv_cambios = cv_P[fuera]
n_transiciones = np.isfinite(cv_cambios).sum()
cv_mediano = np.nanmedian(cv_cambios) if n_transiciones else np.nan
```

Reportar el CV mediano, las transiciones incluidas y excluidas, y la desviación estándar absoluta de las 12 probabilidades de cambio. Comparar ambos conjuntos de datos también sobre un subconjunto común de transiciones válidas.

**Justificación:** una probabilidad estimada en cero no implica automáticamente incertidumbre nula. Comparar medianas de conjuntos distintos puede generar conclusiones engañosas.

**Resultado esperado:** una comparación transparente de la precisión entre MT-CYB y la mitocondria completa.

### Cambio 13. Diagnosticar las raíces matriciales y el recorte de probabilidades

**Prioridad: alta.**

**Situación actual:** `raiz_un_paso()` calcula `expm(logm(D) / m).real`, recorta las entradas negativas y renormaliza las filas.

**Cambio propuesto:** registrar la magnitud de la parte imaginaria, la cantidad de entradas negativas y el error de reconstrucción de la matriz original, tanto en las matrices iniciales como en cada réplica bootstrap.

```python
def raiz_un_paso_diagnostico(D, m):
    R_compleja = expm(logm(D) / m)
    error_imaginario = np.max(np.abs(R_compleja.imag))
    R = R_compleja.real
    negativas = int((R < -1e-12).sum())
    P = np.clip(R, 0.0, None)
    P = P / P.sum(axis=1, keepdims=True)
    error_reconstruccion = np.max(np.abs(
        np.linalg.matrix_power(P, m) - D
    ))
    return P, {
        "parte_imaginaria": error_imaginario,
        "negativas": negativas,
        "error_reconstruccion": error_reconstruccion
    }
```

Si la parte imaginaria es material, marcar la raíz como problemática y no aceptar silenciosamente su parte real. En la implementación definitiva se deben controlar también las filas de suma nula y los resultados no finitos.

**Justificación:** el recorte y la renormalización buscan garantizar $P_{ij}\geq0$ y $\sum_jP_{ij}=1$, pero no garantizan $P^m=D$. El diagnóstico es especialmente importante para el macaco con MT-CYB.

**Resultado esperado:** distinguir raíces numéricamente válidas de aproximaciones modificadas y cuantificar su error de reconstrucción. La tolerancia `1e-12` es propuesta, no un requisito teórico.

### Cambio 14. Recalcular y comparar los resultados del bootstrap

**Prioridad: alta.**

**Situación actual:** los resultados originales corresponden al bootstrap sin suavizado en la distribución generadora.

**Cambio propuesto:** conservar los resultados originales y compararlos con los obtenidos mediante el cambio 8. La estructura de la tabla, con los valores reportados en la validación complementaria anterior, sería:

| Especie | CV gen original | CV gen modificado | CV mito original | CV mito modificado |
|---|---:|---:|---:|---:|
| Chimpancé | 0,191 | 0,532 | 0,220 | 0,218 |
| Gorila | 0,320 | 0,438 | 0,167 | 0,154 |
| Orangután | 0,291 | 0,319 | 0,103 | 0,106 |
| Gibón | 0,305 | 0,300 | 0,095 | 0,095 |
| Macaco | 0,309 | 0,315 | 0,085 | 0,079 |

Actualizar estos valores al ejecutar la implementación definitiva y documentar semillas y número de réplicas.

**Justificación:** reconocer una limitación no basta cuando es posible cuantificar su impacto. La comparación permite evaluar la sensibilidad de las conclusiones a la distribución generadora.

**Resultado esperado:** conclusiones mejor fundamentadas sobre la precisión relativa de ambos conjuntos de datos.

## 3. Reversibilidad y consistencia del modelo matemático

**Secciones afectadas: 3.3–3.7, 4.4–4.9 y resultados.**

### Cambio 15. Garantizar la consistencia de la hipótesis de reversibilidad

**Prioridad: alta.**

**Situación actual:** se utilizan resultados que requieren balance detallado exacto, $\pi_iP_{ij}=\pi_jP_{ji}$, aunque las matrices estimadas son aproximadamente reversibles. En particular, se utiliza $F_n=\Pi P^{2n}$.

**Cambio propuesto:** evaluar tres alternativas antes de modificar el modelo:

| Alternativa | Modificación | Impacto |
|---|---|---|
| A. Conservar la aproximación | Mantener las matrices y cuantificar el error de la aproximación reversible, identificando expresamente las fórmulas aproximadas | Bajo; principalmente documental y diagnóstico |
| B. Distribución conjunta general | Usar $F_n=(P^n)^\top\Pi P^n$ y $q(n)=\operatorname{tr}(F_n)$; ajustar estimadores, derivadas, método delta y horizonte | Alto; marco teórico y código |
| C. Matriz exactamente reversible | Simetrizar los flujos estacionarios y recalcular los resultados | Medio; calibración y resultados posteriores |

Para la alternativa C:

$$
W=\frac{\Pi P+P^\top\Pi}{2},\qquad P_{\mathrm{rev}}=\Pi^{-1}W.
$$

```python
def matriz_reversible(P):
    pi = distribucion_estacionaria(P)
    Pi = np.diag(pi)
    W = (Pi @ P + P.T @ Pi) / 2
    P_rev = W / pi[:, None]
    return P_rev, pi

P_rev, pi = matriz_reversible(P)
error = np.max(np.abs(P_rev - P))
error_balance = np.max(np.abs(
    np.diag(pi) @ P_rev - P_rev.T @ np.diag(pi)
))
```

Verificar nuevamente la positividad de los valores propios y las demás hipótesis del modelo. La simetrización no garantiza por sí sola embebibilidad en tiempo continuo ni una raíz exacta de la matriz observada.

**Justificación:** el cumplimiento aproximado de una hipótesis no permite aplicar una igualdad teórica como si fuera exacta. La alternativa C conserva buena parte del marco original, pero modifica la calibración.

**Resultado esperado:** correspondencia clara entre las hipótesis, los teoremas y la implementación. Se recomienda comparar A y C antes de decidir, sin imponer una alternativa todavía.

### Cambio 16. Verificar las hipótesis espectrales utilizadas en los estimadores

**Prioridad: alta.**

**Situación actual:** `descomposicion()` comprueba que los valores propios sean reales, pero posteriormente utiliza `np.log(lam)` y `lam ** m` para exponentes reales.

**Cambio propuesto:** verificar explícitamente la positividad de los valores propios y el condicionamiento de la descomposición.

```python
lam, V = np.linalg.eig(P)
if np.max(np.abs(lam.imag)) > 1e-12:
    raise ValueError("Valores propios complejos")
lam = lam.real
if np.any(lam <= 0):
    raise ValueError("Valores propios no positivos")
if np.linalg.cond(V) > 1e10:
    raise ValueError("Descomposición espectral inestable")
```

Comprobar también estocasticidad, irreducibilidad, aperiodicidad, balance detallado y monotonía de la función de identidad. Si se utilizan potencias fraccionarias como matrices de transición, comprobar su validez en el dominio empleado; la positividad espectral no basta para garantizarla.

**Justificación:** una cadena estocástica, irreducible y aperiódica no necesariamente tiene todos sus valores propios positivos. La inversión mediante bisección requiere una función monótona en el dominio correspondiente.

**Resultado esperado:** evitar utilizar matrices que incumplan las hipótesis de los estimadores. Los umbrales numéricos son propuestas ajustables.

## 4. Simulación del sesgo, varianza y saturación

**Secciones afectadas: 4.8, 4.9 y 5.4.**

### Cambio 18. Simular explícitamente las dos ramas desde el ancestro común

**Prioridad: alta, condicionada a la decisión del cambio 15.**

**Situación actual:** `simular_par()` genera una base estacionaria y la evoluciona durante $m=2n$ pasos. La equivalencia con dos ramas evolutivas requiere reversibilidad.

**Cambio propuesto:** si no se garantiza reversibilidad exacta, generar el ancestro común y dos ramas independientes.

```python
def simular_par(P, pi, n, L, r):
    Z = psi_lote(pi, rng.random((r, L)))
    P_n = np.linalg.matrix_power(P, n)
    X = phi_lote(Z, rng.random((r, L)), P_n)
    Y = phi_lote(Z, rng.random((r, L)), P_n)
    return (X == Y).mean(axis=1)
```

Actualizar las llamadas para utilizar $n=t/\Delta t$ en lugar de $m=2t/\Delta t$. Ajustar de manera consistente la función de identidad del estimador según la alternativa elegida en el cambio 15.

**Justificación:** una sola trayectoria de $2n$ pasos y dos ramas de $n$ pasos son distribucionalmente equivalentes bajo estacionariedad y reversibilidad, pero no necesariamente cuando la matriz no es reversible.

**Resultado esperado:** que la generación de datos corresponda al modelo evolutivo planteado. No es indispensable cambiar el algoritmo si se adopta una matriz exactamente reversible.

### Cambio 19. Corregir el tratamiento de las réplicas saturadas

**Prioridad: alta.**

**Situación actual:** `np.nanmean(t_hat)` y `np.nanstd(t_hat)` excluyen las simulaciones sin estimación finita.

**Cambio propuesto:** separar explícitamente las réplicas válidas de las fallidas y calcular estadísticas condicionales. Diferenciar saturación de otros errores numéricos o límites de búsqueda cuando corresponda.

```python
validas = np.isfinite(t_hat)
estimaciones = t_hat[validas]
n_total = len(t_hat)
n_validas = validas.sum()
n_fallidas = n_total - n_validas
prob_fallo = n_fallidas / n_total
media_condicional = np.mean(estimaciones) if n_validas else np.nan
sesgo_condicional = media_condicional - t
de_condicional = (
    np.std(estimaciones, ddof=1) if n_validas > 1 else np.nan
)
```

Reportar réplicas totales, válidas, saturadas, otros fallos, probabilidad de saturación, media, sesgo y desviación estándar condicionales.

**Justificación:** a 800 Ma, el resultado reportado anteriormente para MT-CYB presenta alrededor del 43% de réplicas saturadas. La media de aproximadamente 594 Ma solo describe las réplicas válidas:

$$
\operatorname{E}[\hat t\mid\hat t\text{ es finita}]-t.
$$

**Resultado esperado:** evitar interpretar las estadísticas condicionales como medidas globales de un estimador que puede fallar con frecuencia.

### Cambio 20. Corregir la definición del coeficiente de variación

**Prioridad: alta.**

**Situación actual:** el informe denomina CV a $\operatorname{DE}(\hat t)/t$.

**Cambio propuesto:** conservar el indicador, pero denominarlo desviación estándar relativa al tiempo verdadero (DER). Opcionalmente, calcular también el CV convencional.

$$
DER=\frac{\operatorname{DE}(\hat t)}{t},\qquad
CV=\frac{\operatorname{DE}(\hat t)}{\operatorname{E}[\hat t]}.
$$

```python
der = de_condicional / t if t > 0 else np.nan
cv = (de_condicional / media_condicional
      if media_condicional > 0 else np.nan)
```

En presencia de saturación, identificar ambos indicadores como condicionales cuando se calculan únicamente sobre estimaciones válidas.

**Justificación:** los denominadores representan cantidades distintas y solo son aproximadamente equivalentes cuando el estimador tiene poco sesgo.

**Resultado esperado:** preservar el criterio original del horizonte con terminología estadística correcta.

## 5. Intervalos de confianza y horizonte del reloj

### Cambio 26. Corregir las barras de error de la Figura 3

**Prioridad: alta. Sección afectada: 5.3.**

**Situación actual:** la figura representa tiempos estimados dejando una especie fuera, pero las desviaciones estándar se calculan con `P_consenso[d]`, que incluye las cinco especies.

**Cambio propuesto:** calcular la incertidumbre de cada estimación con su correspondiente matriz de calibración.

```python
P_loo = consenso([
    P_un_paso[d][o] for o in especies if o != e
])
pi_loo = distribucion_estacionaria(P_loo)
p, dp = identidad_esperada(P_loo, pi_loo)
```

Si las barras representan un intervalo de confianza aproximado, evaluar la desviación estándar en el tiempo estimado. Si representan la dispersión esperada en el tiempo verdadero de referencia, identificarlo expresamente. Adaptar la función de identidad a la decisión del cambio 15.

**Justificación:** cada matriz de calibración determina una función de identidad y una incertidumbre diferentes. No es consistente combinar estimaciones y barras calculadas con matrices distintas.

**Resultado esperado:** una Figura 3 coherente con la validación dejando una especie fuera.

## 6. Resultados y conclusiones

### Cambio 33. Corregir las afirmaciones de resultados y conclusiones

**Prioridad: alta. Secciones afectadas: 5 y 6.**

**Situación actual:** algunas interpretaciones son más generales que lo permitido por los experimentos.

**Cambio propuesto:** actualizar las afirmaciones una vez recalculados los resultados de los cambios anteriores.

| Afirmación actual o implícita | Interpretación propuesta |
|---|---|
| El estimador es prácticamente insesgado en todo el rango. | El sesgo es reducido en determinadas escalas temporales bajo el modelo generador; cerca de la saturación las estadísticas deben identificarse como condicionales. |
| La desviación estándar coincide con el método delta en todo el rango. | La aproximación delta funciona adecuadamente en tiempos cortos e intermedios y pierde precisión cerca de la saturación. |
| El reloj funciona hasta 788 Ma. | El horizonte de aproximadamente 788 Ma corresponde al modelo fijo original y al criterio de desviación estándar relativa del 10%; no constituye una validación biológica. |
| La discrepancia entre el error observado y el simulado es el error de modelo. | Las discrepancias sugieren limitaciones de especificación y calibración no explicadas completamente por la variabilidad muestral evaluada. |
| La causa es la heterogeneidad de tasas entre sitios. | La heterogeneidad de tasas es una explicación plausible que requiere contraste directo. |
| La matriz es reversible. | La matriz es aproximadamente reversible, salvo que se imponga explícitamente esta propiedad. |

**Justificación:** las conclusiones deben corresponder a las hipótesis, las métricas y el alcance de los experimentos efectivamente realizados.

**Resultado esperado:** distinguir resultados demostrados, evidencia empírica, aproximaciones y explicaciones todavía no verificadas.

## 7. Resumen para seleccionar modificaciones

| Selección | Cambio | Sección | Esfuerzo estimado |
|---|---|---|---|
| [ ] | 3. Error estándar Monte Carlo | 4.6 | Bajo |
| [ ] | 4. Interpretación de intervalos | 4.6 / 5.2 | Bajo |
| [ ] | 5. Validación teórica conjunta | 4.6 | Bajo |
| [ ] | 8. Distribución generadora bootstrap | 4.7 | Bajo |
| [ ] | 12. Denominadores nulos del CV | 4.7 | Bajo |
| [ ] | 13. Diagnóstico de raíces matriciales | 4.4 / 4.7 | Medio |
| [ ] | 14. Recalcular bootstrap | 5.5 | Bajo |
| [ ] | 15. Resolver reversibilidad | 3.3–5.5 | Variable según alternativa |
| [ ] | 16. Hipótesis espectrales | 4.8 | Bajo |
| [ ] | 18. Simular dos ramas | 4.9 | Bajo; depende del cambio 15 |
| [ ] | 19. Réplicas saturadas | 4.9 | Bajo |
| [ ] | 20. Denominación del CV | 4.9 / 5.4 | Bajo |
| [ ] | 26. Barras de error de Figura 3 | 5.3 | Bajo |
| [ ] | 33. Resultados y conclusiones | 5 / 6 | Bajo |

**Dependencias:** resolver primero el cambio 15 y verificar las hipótesis del cambio 16; después ajustar las simulaciones y estimadores afectados. Los cambios 8, 12 y 13 preceden al recálculo del bootstrap (14). El cambio 3 complementa al 4. El cambio 33 debe realizarse al finalizar los recálculos.

**Alcance:** se conserva la clasificación anterior. Se excluye el cambio 23, cuya prioridad era condicional a implementar el cambio 22 (prioridad media). Este documento no implica una nueva ejecución ni una modificación del notebook. Los resultados numéricos citados proceden de la revisión anterior y deberán verificarse en la implementación definitiva.
