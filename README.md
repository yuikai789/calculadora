# Calculadora

Calculadora de escritorio en Python/Tkinter con conversión de unidades, matemáticas generales y física básica. Diseñada para ser rápida de usar: todo se calcula al escribir y hay atajos de teclado.

## Requisitos

- Python 3.10+ (probado con Python 3.14)
- Tkinter (viene incluido con Python en Windows; verificable con `python -c "import tkinter"`)

No requiere dependencias externas.

## Cómo ejecutar

```
python main.py
```

## Estructura

| Archivo | Contenido |
|---|---|
| `main.py` | Ventana principal, tema oscuro, pestañas y atajos de teclado |
| `conversion.py` | Conversión de unidades + clase `ConversionTab` |
| `matematicas.py` | Evaluador de expresiones seguro + clase `MatematicasTab` |
| `fisica.py` | Fórmulas de física + clase `FisicaTab` |
| `tiempo.py` | Tiempos de tareas + tiempo de descarga + clase `TiempoTab` |
| `finanzas.py` | Calculadoras financieras + clase `FinanzasTab` |
| `tema.py` | Tema centralizado, modos y acentos personalizados |
| `config_calculadora.json` | Preferencias visuales guardadas (modo/acento) |
| `icono.ico` | Icono de la ventana y del ejecutable |

## Lo que ya está hecho

### Pestaña Conversión (Ctrl+1)
- 11 categorías: longitud, masa, temperatura, tiempo, velocidad, área, volumen, presión, energía, potencia y datos.
- Conversión en vivo (no hay botón: se recalcula al escribir).
- Temperatura manejada con fórmulas especiales (°C, °F, K).
- Botón ⇅ para intercambiar unidades "De" / "A".
- Formato de resultado inteligente (notación científica en extremos y lectura humana en magnitudes grandes).

### Pestaña Matemáticas (Ctrl+2)
- Entrada de expresión libre + teclado en pantalla (dígitos, `()`, `%`, `±`, `× ÷ - +`).
- Operador `^` para potencias.
- Funciones: `sqrt cbrt abs sin cos tan asin acos atan log ln exp floor ceil round fact rad deg min max pow`.
- Constantes: `pi`, `e`, `tau`, `phi`.
- Evaluación segura: solo se permiten símbolos de una lista blanca (sin `eval` arbitrario).
- Enter evalúa y muestra resultado + historial; doble clic en historial reutiliza un cálculo.
- Esc limpia la expresión.

### Pestaña Física (Ctrl+3)
- 18 fórmulas, cada una resuelve cualquier incógnita (dropdown "Calcular"):
  - Velocidad `v = d/t`
  - Fuerza `F = m·a`
  - Peso `W = m·g` (g predefinido en 9.81)
  - Energía cinética `Ek = ½·m·v²`
  - Densidad `ρ = m/V`
  - Trabajo `W = F·d`
  - Potencia `P = W/t`
  - Presión `p = F/A`
  - Ley de Ohm `V = I·R`
  - Aceleración `a = Δv/Δt`
  - Energía potencial `Ep = m·g·h`
  - Ley de Hooke `F = k·x`
  - Caudal `Q = V/t`
  - Momento `p = m·v`
  - Campo gravitatorio `g = G·M/r²` (G predefinido)
  - Período de un péndulo `T = 2π√(L/g)`
  - Frecuencia `f = 1/T`
  - Energía fotónica `E = h·f` (h predefinido)
- Enter en cualquier campo calcula; los valores por defecto (como `g`) se rellenan solos.

### Pestaña Tiempo (Ctrl+4)
- **Tiempo de tareas**: agrega grupos de "cantidad × duración por tarea" (ej. 143 de 5 min, 23 de 30 min, 18 de 1 min). Suma el total y lo muestra en la unidad que elijas (s, min, h, día, semana, año) más un desglose automático (`23 h 43 min`). Botones para quitar/vaciar y contador de tareas.
- **Tiempo de descarga**: tamaño del archivo (B…TB) × velocidad (B/s, kb/s, MB/s…) → tiempo en la unidad elegida o desglose automático. Ej: 25.32 GB a 771 kb/s → `3 d 4 h 31 min 26 s`.

### Pestaña Finanzas (Ctrl+5)
- **Interés simple**: capital × tasa × tiempo → interés y total.
- **Interés compuesto**: capital, tasa anual y años → monto final e interés ganado.
- **IVA**: precio e IVA (%) → precio final e IVA aplicado.
- **Porcentaje**: valor y porcentaje → resultado.
- **Regla de tres**: `a/b = c/x` → resuelve `x`.
- **Cotización / divisa (tasa fija)**: cantidad × tasa manual → resultado.
- Se calcula automáticamente al escribir; Enter fuerza el cálculo.

### Generales
- Tema moderno con modo claro/oscuro y acentos personalizables (persisten en `config_calculadora.json`).
- UI con cards, estados hover, pestañas resaltadas y controles de personalización en el header.
- Cálculos con debounce en conversión/física/finanzas para mejor respuesta al escribir.
- Copiar resultado rápido en conversión y matemáticas.
- Atajos: `Ctrl+1..5` o `Alt+1..5` cambian de pestaña; `Ctrl+Tab` cicla.
- Errores controlados (muestran "Error" sin crashear) y resultados no finitos (NaN/Inf) detectados.
- En Windows la consola de Python se oculta automáticamente al abrir la ventana.

## Crear el .exe

Para compilar en Windows 64 bits:

```
python -m PyInstaller --onefile --windowed --name Calculadora --icon icono.ico --add-data "icono.ico;." main.py --clean --noconfirm
```

O ejecuta `compilar_exe.bat`.

- `--windowed`: sin consola al abrir (solo la ventana de la app).
- `--icon icono.ico`: usa el icono del ejecutable.
- `--add-data "icono.ico;."`: incluye el icono para la ventana en runtime.
- El ejecutable es autocontenido; se puede copiar a cualquier carpeta y doble clic.

## Útil para seguir (ideas / continuar luego)

### Pendiente / mejorar
- [ ] Moneda con tasas en vivo (necesitaría internet o un archivo de tasas a actualizar).
- [ ] Más categorías de conversión: caudal, fuerza, información (binario vs decimal), ángulo, densidad, par torcedor.
- [ ] Unidades imperiales/otras en categorías existentes.
- [ ] Historial persistente con formato más robusto (ej. JSON) y control de tamaño.
- [ ] Más atajos: números 0-9 + operadores en Matemáticas, `/` inverso en Conversión, etc.
- [ ] Sonido / feedback visual al calcular.
- [x] Personalización visual (modo claro/oscuro y acentos).

### Tests / robustez
- [ ] Suite de pruebas unitarias para `convertir()`, `evaluar()`, `solve` de física, `desglose()` y finanzas.
- [ ] Cubrir divisiones entre 0, valores negativos, `inf`/`nan` y overflow en todas las pestañas.
- [ ] Probar en otros sistemas (macOS/Linux) y ajustar el tema si hace falta.

### Funciones nuevas posibles
- [ ] Pestaña "Fecha/Horas" (diferencia entre fechas, suma de horas).
- [x] Pestaña "Finanzas" (interés simple/compuesto, IVA, porcentajes).
- [ ] Tabla periódica básica con masas molares para convertirse en química.
- [ ] modo expresión con variables guardadas (como `a = 3` y luego `2a+1`).

## Cómo se verificó (log de desarrollo)

- 2026-08-20: creada la app desde cero en `calculadora/`.
- Conversión verificada: `1 km → 0.621371 mi`, `100 °C → 212 °F`.
- Matemáticas verificada: `sqrt(16)+2^3 = 12`, `2^10 = 1024`.
- Física verificada: `F = 5kg·2m/s² → 10 N`, `V = 2A·3Ω → 6 V`, `v` desde `Ek=9 J, m=2 kg → 3 m/s`.
- Bug corregido: en física, los argumentos posicionales no coincidían cuando la incógnita no era la primera variable; se cambió a pasar diccionarios `o` a cada función `solve`.
- Verificación de interfaz hecha creando las pestañas con `tk.Tk` oculto (`withdraw`) y llamando a los handlers directos; sin errores.
- Bug corregido: `<Control-tab>` no funcionaba en Windows porque el keysym en tkinter es `"Tab"` (T mayúscula), no `"tab"`.
- Cambio: la ventana ahora abre en 760×560, con tamaño mínimo 760×560.
- Corrección visual: los textos claros sobre fondo oscuro ahora se aplican en todos los campos (historial de Matemáticas y desplegable/readonly de combobox incluidos).
- Bug corregido: en Matemáticas los botones/historial se recortaban y ocultaban el texto en ventanas pequeñas (tamaños fijos). Se compactó el layout (padding, fuentes, botones y listbox flexibles) para que el contenido escale con la ventana y quepa completo en el tamaño mínimo.
- Verificación de interfaz repetida creando las pestañas en `tk.Tk` oculto y ejercitando los handlers directos (conversión, mat, física, tiempo) sin errores; divisiones entre 0 muestran "Error" sin crashear.