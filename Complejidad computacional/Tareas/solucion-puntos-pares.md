# Taller 2 (Cadenas de Markov): puntos pares

**Notación.** $p_{ij}(n)=P(X_n=j\mid X_0=i)$; $f_{ij}=P_i(T_j<\infty)$ con $T_j=\min\lbrace n\ge 1: X_n=j\rbrace$; $i\leftrightarrow j$ significa que los estados se comunican. Usamos dos hechos estándar:

- **(H1)** En una cadena finita toda clase cerrada es recurrente (positiva) y toda clase no cerrada es transitoria.
- **(H2)** La recurrencia y el periodo son propiedades de clase.

---

## Punto 2. Clasificación de $X$ y $Y$ (Taller 1, ejercicio 13)

Espacio de estados $\lbrace 0,1,2,3,4\rbrace$.

**Cadena $X$.** De la matriz $P_X$: $0\to 1,2,3,4$ (prob. $1/4$ cada uno), $1\to 0$, $2\to 1$, $3\to 2$, $4\to 3$ (prob. $1$).

El ciclo $0\to 4\to 3\to 2\to 1\to 0$ tiene todas sus transiciones con probabilidad positiva, así que cada estado alcanza a todos los demás: **$X$ es irreducible**, con una sola clase $\lbrace 0,1,2,3,4\rbrace$, que es cerrada. Por (H1), **todos los estados de $X$ son recurrentes (positivos)**; no hay transitorios.

*Adicional:* $0\to1\to0$ (longitud 2) y $0\to2\to1\to0$ (longitud 3) dan $d(0)=\gcd(2,3,\dots)=1$; la cadena es aperiódica.

**Cadena $Y$.** De $P_Y$: $0\to 1$ ($2/3$), $0\to 2$ ($1/3$); $1,2\to 3$ ($3/4$), $1,2\to 4$ ($1/4$); $3,4\to 0$ (prob. $1$).

Los ciclos $0\to1\to3\to0$ y $0\to2\to4\to0$ pasan por todos los estados y ambos contienen a $0$, luego todo estado se comunica con $0$ y, por transitividad, con todos: **$Y$ es irreducible**. Por (H1), **todos los estados de $Y$ son recurrentes (positivos)**.

*Adicional:* el espacio se parte en $C_0=\lbrace0\rbrace$, $C_1=\lbrace1,2\rbrace$, $C_2=\lbrace3,4\rbrace$ y toda transición va de $C_r$ a $C_{r+1 \bmod 3}$; entonces todo retorno tiene longitud múltiplo de $3$, y como existe uno de longitud $3$, **$Y$ tiene periodo 3**.

---

## Punto 4. Potencias de la forma canónica

$$P=\begin{pmatrix} Q & B\\ 0 & R\end{pmatrix},\qquad Q\in\mathbb R^{n\times n}\ (\text{transitorios}),\ R\in\mathbb R^{m\times m}\ (\text{recurrentes}).$$

### (a)

**Afirmación.** Para todo $k\ge 1$,
$$P^k=\begin{pmatrix} Q^k & B_k\\ 0 & R^k\end{pmatrix},\qquad B_k=\sum_{j=0}^{k-1} Q^{j}\,B\,R^{\,k-1-j}.$$

*Demostración (inducción en $k$).* Para $k=1$, $B_1=B$. Si vale para $k$, multiplicando por bloques:
$$P^{k+1}=P^kP=\begin{pmatrix} Q^{k+1} & Q^kB+B_kR\\ 0 & R^{k+1}\end{pmatrix},$$
y $Q^kB+B_kR=Q^kB+\sum_{j=0}^{k-1}Q^jBR^{k-j}=\sum_{j=0}^{k}Q^jBR^{k-j}=B_{k+1}$. $\blacksquare$

En particular:
$$P^2=\begin{pmatrix} Q^2 & QB+BR\\ 0 & R^2\end{pmatrix},\quad P^3=\begin{pmatrix} Q^3 & Q^2B+QBR+BR^2\\ 0 & R^3\end{pmatrix},\quad P^4=\begin{pmatrix} Q^4 & Q^3B+Q^2BR+QBR^2+BR^3\\ 0 & R^4\end{pmatrix}.$$

### (b)

Si todos los recurrentes son absorbentes, $R=I_m$, y por (a)
$$P^k=\begin{pmatrix} Q^k & S_kB\\ 0 & I_m\end{pmatrix},\qquad S_k=I+Q+\dots+Q^{k-1}.$$

**Paso 1: $Q^k\to 0$.** Para $i,j$ transitorios, el número esperado de visitas a $j$ partiendo de $i$ es $\sum_{k\ge0}p_{ij}(k)=\sum_k (Q^k)_{ij}<\infty$ (porque $j$ es transitorio, $E_i[\text{visitas a } j]=\delta_{ij}+f_{ij}/(1-f_{jj})<\infty$). El término general de una serie convergente tiende a $0$, así que $(Q^k)_{ij}\to0$.

**Paso 2: $I-Q$ es invertible.** Si $(I-Q)x=0$, entonces $x=Qx=Q^kx\to0$, luego $x=0$.

**Paso 3: $S_k\to N:=(I-Q)^{-1}$.** Telescópicamente $(I-Q)S_k=I-Q^k$, así que $S_k=N(I-Q^k)\to N$ por el paso 1.

Por continuidad del producto,
$$\lim_{k\to\infty}P^k=\begin{pmatrix} 0_{n\times n} & (NB)_{n\times m}\\ 0_{m\times n} & I_{m}\end{pmatrix}.\qquad\blacksquare$$

*Interpretación:* $(NB)_{ij}$ es la probabilidad de que el transitorio $i$ sea absorbido en $j$.

---

## Punto 6. Ruina del jugador ($a=3$, total $7$, $p=q=1/2$)

Sea $X_n$ el capital de $A$; es una caminata simple simétrica en $\lbrace0,\dots,7\rbrace$, con $0$ y $7$ absorbentes y $X_0=3$. Los estados $1,\dots,6$ son transitorios (desde cualquiera se llega a un absorbente con probabilidad positiva sin volver), así que el juego termina casi seguramente.

### (a)

Sea $h(i)=P_i(\text{llegar a }7)$. Condicionando en el primer paso:
$$h(i)=\tfrac12h(i+1)+\tfrac12h(i-1),\quad 1\le i\le 6,\qquad h(0)=0,\ h(7)=1.$$
Entonces $h(i+1)-h(i)=h(i)-h(i-1)$: $h$ es lineal, y con las condiciones de frontera $h(i)=i/7$. (La solución es única: la diferencia de dos soluciones es lineal y se anula en $0$ y $7$.)

$$\boxed{P(A\text{ gana})=h(3)=\tfrac37\approx 0.4286}$$

### (b)

Sea $m(i)=E_i[T]$, con $T$ el número de rondas. $m$ es finito (cadena finita absorbente) y
$$m(i)=1+\tfrac12m(i+1)+\tfrac12m(i-1),\quad 1\le i\le 6,\qquad m(0)=m(7)=0.$$
Proponemos $m(i)=i(7-i)$: cumple la frontera y
$$1+\tfrac12\big[(i+1)(6-i)+(i-1)(8-i)\big]=1+\tfrac12\,(14i-2i^2-2)=i(7-i).$$
Por la misma unicidad que en (a) (la diferencia de dos soluciones es lineal y nula en los extremos),

$$\boxed{E[T]=m(3)=3\cdot4=12\ \text{rondas}}$$

---

## Punto 8. Precio de una acción

Estados: $S$ (subió), $B$ (bajó).
$$P=\begin{pmatrix} 0.8 & 0.2\\ 0.6 & 0.4\end{pmatrix}\quad(\text{filas y columnas en orden } S,B).$$
La cadena es finita e irreducible, luego recurrente positiva.

### (a)
Partiendo de $B$, no subir nunca exige quedarse en $B$ para siempre:
$$f_{BS}=\sum_{n\ge1}(0.4)^{n-1}(0.6)=\frac{0.6}{1-0.4}=\boxed{1}.$$

### (b)
Por el primer paso, $m_{SS}=1+0.2\,m_{BS}$, y $m_{BS}=1/0.6=5/3$ (tiempo geométrico de salida de $B$). Entonces
$$m_{SS}=1+\tfrac{0.2\cdot5}{3}=\boxed{\tfrac43\approx1.33}.$$
Comprobación: la distribución estacionaria cumple $0.2\,\pi_S=0.6\,\pi_B$, así $\pi=(3/4,\,1/4)$ y $m_{SS}=1/\pi_S=4/3$.

### (c)
Sea $V_S=\sum_{n\ge0}\mathbf 1\lbrace X_n=S\rbrace$ el número total de días en que sube. Para $k\ge1$, por la propiedad fuerte de Markov,
$$P_S(V_S=k)=f_{SS}^{\,k-1}(1-f_{SS}).$$
Como $S$ es recurrente, $f_{SS}=1$, y por tanto
$$\boxed{P_S(V_S=3)=0}:$$
casi seguramente la acción sube infinitos días.

*Si la pregunta se lee como "sube exactamente tres días seguidos al comienzo (contando el día inicial) y luego baja"*, la respuesta es $(0.8)^2(0.2)=0.128$.

---

## Punto 10. Programa deportivo

### (a)
Estados: $1$ básico, $2$ intermedio, $3$ avanzado, $\mathrm{Ab}$ abandona, $\mathrm{Co}$ completa. $\mathrm{Ab}$ y $\mathrm{Co}$ son **absorbentes** (recurrentes); $1,2,3$ son **transitorios**, pues cada uno tiene probabilidad positiva de ir a un absorbente sin retorno. En forma canónica (orden $1,2,3,\mathrm{Ab},\mathrm{Co}$):
$$P=\left(\begin{array}{ccc|cc}
0.20 & 0.65 & 0 & 0.15 & 0\\
0 & 0.10 & 0.75 & 0.15 & 0\\
0 & 0 & 0.05 & 0.10 & 0.85\\ \hline
0 & 0 & 0 & 1 & 0\\
0 & 0 & 0 & 0 & 1
\end{array}\right)=\begin{pmatrix}Q&B\\0&I\end{pmatrix}.$$

La matriz fundamental $N=(I-Q)^{-1}$, que es triangular superior, es
$$N=\begin{pmatrix} \tfrac54 & \tfrac{65}{72} & \tfrac{325}{456}\\[2pt] 0 & \tfrac{10}{9} & \tfrac{50}{57}\\[2pt] 0&0&\tfrac{20}{19}\end{pmatrix}\approx\begin{pmatrix}1.250&0.903&0.713\\0&1.111&0.877\\0&0&1.053\end{pmatrix},\qquad NB\approx\begin{pmatrix}0.394&0.606\\0.254&0.746\\0.105&0.895\end{pmatrix}.$$

### (b)
$f_{11}=0.2<1$, así que $1$ es transitorio y el número de visitas a $1$ es geométrico, finito casi seguramente: la probabilidad es $\boxed{1}$.

### (c)
$n_{11}=\dfrac{1}{1-0.2}=\boxed{1.25\ \text{meses}}$.

### (d)
Para llegar a $3$ hay que pasar por $2$. Desde $1$, la probabilidad de salir hacia $2$ es $\frac{0.65}{0.80}$, y desde $2$ la de salir hacia $3$ es $\frac{0.75}{0.90}$:
$$f_{13}=\frac{0.65}{0.8}\cdot\frac{0.75}{0.9}=\frac{65}{96}\approx\boxed{0.677}.$$
Coincide con $f_{13}=n_{13}/n_{33}$.

### (e)
Es salir del nivel $1$ directamente hacia $\mathrm{Ab}$: $\dfrac{0.15}{0.80}=\boxed{\tfrac{3}{16}=0.1875}$.

### (f)
$$a_{1,\mathrm{Co}}=(NB)_{1,\mathrm{Co}}=n_{13}\cdot0.85=\frac{65}{96}\cdot\frac{0.85}{0.95}=\frac{1105}{1824}\approx\boxed{0.606}.$$

### (g)
Tiempo esperado hasta la absorción: suma de la fila $1$ de $N$,
$$t_1=\tfrac54+\tfrac{65}{72}+\tfrac{325}{456}=\tfrac{490}{171}\approx\boxed{2.87\ \text{meses}}.$$

### (h)
Lo leemos como el tiempo esperado **dado que completa** el programa. Condicionado a terminar, el deportista pasa por $1,2,3$, y en cada nivel la permanencia es geométrica con parámetro la probabilidad de salir (el tipo de salida es independiente de la duración). Por tanto
$$E[T\mid \mathrm{Co}]=\frac{1}{0.8}+\frac{1}{0.9}+\frac{1}{0.95}=\frac{2335}{684}\approx\boxed{3.41\ \text{meses}}.$$
Lo comprobamos numéricamente con $\sum_j n_{1j}\,a_{j,\mathrm{Co}}\,/\,a_{1,\mathrm{Co}}$. Si en cambio se quiere el tiempo hasta salir del programa por cualquier vía, la respuesta es la de (g).

### (i)
El número esperado es $100\cdot a_{1,\mathrm{Co}}\approx 60.6$, es decir, **unos 61 deportistas**.
