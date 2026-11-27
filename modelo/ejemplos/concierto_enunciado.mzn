% =============================================================================
%  ¿Dónde pongo mi concierto?  —  Proyecto 2, ADA II (2026-2)
%  Plantilla maestra del modelo (Desarrollador 1)
%
%  El generador de la GUI reemplaza los 5 marcadores {{...}} de la sección
%  DATOS (al final del archivo). Todo lo demás es fijo.
% =============================================================================

% ---------------------------------------------------------------- PARÁMETROS
int: N;                                  % lado del cuadrado (el Valle): coordenadas 0..N
int: M;                                  % número de ciudades
set of int: CIUDADES = 1..M;
array[CIUDADES] of string: nombre;       % nombre de cada ciudad
array[CIUDADES] of int: X;               % coordenada X de cada ciudad
array[CIUDADES] of int: Y;               % coordenada Y de cada ciudad

% Validación de los datos: las ciudades deben estar dentro del cuadrado.
constraint assert(N >= 0 /\ M >= 1, "N debe ser >= 0 y M >= 1");
constraint forall(i in CIUDADES)(
  assert(X[i] in 0..N /\ Y[i] in 0..N,
         "La ciudad " ++ nombre[i] ++ " está fuera del cuadrado 0.." ++ show(N))
);

int: BIG = 2 * N;                        % cota de |a - b| para a, b en 0..N (big-M)
int: PESO = 2 * N + 1;                   % peso lexicográfico: equidad primero

% ----------------------------------------------------- VARIABLES DE DECISIÓN
var 0..N: xc;                            % posición X del concierto (entera)
var 0..N: yc;                            % posición Y del concierto (entera)

% Variables auxiliares
array[CIUDADES] of var 0..N: dx;         % |xc - X[i]|
array[CIUDADES] of var 0..N: dy;         % |yc - Y[i]|
array[CIUDADES] of var 0..1: bx;         % 1 si xc >= X[i] (selector del valor absoluto)
array[CIUDADES] of var 0..1: by;         % 1 si yc >= Y[i]
array[CIUDADES] of var 0..BIG: d;        % distancia Manhattan ciudad i - concierto
var 0..BIG: dmax;                        % distancia de la ciudad más lejana
var 0..BIG: dmin;                        % distancia de la ciudad más cercana

% -------------------------------------------- R1. VALOR ABSOLUTO LINEALIZADO
% dx[i] = |xc - X[i]| exacto con una variable binaria y big-M.
% Las dos primeras cotas dan dx >= |.|; las dos últimas obligan a dx a ser
% igual a una de las dos diferencias. Sin ellas el solver podría "inflar" dx
% y fingir equidad.
constraint forall(i in CIUDADES)(
     dx[i] >= xc - X[i]
  /\ dx[i] >= X[i] - xc
  /\ dx[i] <= (xc - X[i]) + BIG * (1 - bx[i])
  /\ dx[i] <= (X[i] - xc) + BIG * bx[i]
);
constraint forall(i in CIUDADES)(
     dy[i] >= yc - Y[i]
  /\ dy[i] >= Y[i] - yc
  /\ dy[i] <= (yc - Y[i]) + BIG * (1 - by[i])
  /\ dy[i] <= (Y[i] - yc) + BIG * by[i]
);

% --------------------------------------------------- R2. DISTANCIA MANHATTAN
constraint forall(i in CIUDADES)( d[i] = dx[i] + dy[i] );

% ---------------------------------------------------- R3. NO SUPERPOSICIÓN
% El concierto no puede quedar dentro de una ciudad. Como todo es entero,
% "estar en la misma posición" equivale a d[i] = 0, así que basta d[i] >= 1.
constraint forall(i in CIUDADES)( d[i] >= 1 );

% ----------------------------------------------- R4. DISTANCIA MÁXIMA Y MÍNIMA
constraint forall(i in CIUDADES)( dmax >= d[i] /\ dmin <= d[i] );

% ------------------------------------------------------------ OBJETIVO
% Equidad: minimizar la brecha (dmax - dmin) entre la ciudad más lejana y la
% más cercana. Desempate: entre las posiciones igual de equitativas, la que
% deja a la ciudad más lejana lo más cerca posible (dmax mínimo).
% Como dmax <= 2N < PESO, una unidad de brecha pesa más que cualquier mejora
% de dmax: el orden es lexicográfico (brecha, dmax).
var int: brecha = dmax - dmin;
solve minimize PESO * brecha + dmax;

% ------------------------------------------------------------ SALIDA
output [
  "Concierto en (X, Y) = (", show(xc), ", ", show(yc), ")\n",
  "Brecha (dmax - dmin) = ", show(dmax - dmin),
  "   |   dmax = ", show(dmax), "   |   dmin = ", show(dmin), "\n",
  "Distancia de cada ciudad:\n"
] ++ [
  "  " ++ nombre[i] ++ " (" ++ show(X[i]) ++ ", " ++ show(Y[i]) ++ "): " ++ show(d[i]) ++ "\n"
  | i in CIUDADES
];

% =============================================================================
% DATOS  (el generador reemplaza los marcadores)
% =============================================================================
N = 12;
M = 5;
nombre = ["Palmira", "Cali", "Buga", "Tulua", "RioFrio"];
X = [2, 10, 11, 0, 1];
Y = [3, 2, 0, 3, 2];
