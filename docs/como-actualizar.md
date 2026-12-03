# Cómo entran y se actualizan los datos

## De dónde salen las EFAs

De tres planillas de Google que mantienen a mano las coordinaciones y la referente:

1. **PyT EFA — Catálogo 2C 2026** — una solapa por carrera, más la tabla de categorías y créditos.
2. **TRANS EFA — Catálogo 2C 2026** — las EFAs transversales a toda la universidad.
3. **Seguimiento Catálogo 2C** — el estado operativo de cada EFA y las que quedaron fuera de catálogo.

## La tarea automática

Todos los días a las 6:58 de la mañana una tarea automática:

1. **Descarga** las tres planillas completas, con todas las solapas y todas las filas.
2. **Compara** contra lo que ya tiene el sistema y actualiza lo que cambió.
3. **Borra** los archivos descargados, porque algunas solapas tienen datos personales de estudiantes.
4. **Informa** qué agregó, qué cambió, qué duplicados descartó y qué falta completar.

Reglas que la tarea no puede saltear:

- **Nunca carga datos personales de estudiantes.** Solo números agregados.
- **No resuelve sola las contradicciones entre planillas.** Las deja anotadas para que la referente decida.
- **No inventa ni completa huecos.** Si falta un dato, queda vacío y aclarado.
- **No reasigna los tickets** de las EFAs que ya existen.
- **No publica** si las pruebas fallan.

## Los duplicados

Es el error más fácil de cometer con estas planillas:

- Una EFA transversal a la facultad aparece repetida en las cuatro solapas de carrera → va **una** vez.
- Una EFA de dos carreras aparece una vez por carrera en el Seguimiento → va **una** vez, con las dos carreras.
- Varias EFAs están a la vez en el catálogo y en "fuera de catálogo" → va **una** vez.

Pero **dos filas con el mismo nombre pueden ser dos EFAs distintas** si son ediciones o
comisiones diferentes. El sistema las numera solo.

## Cómo editar los datos a mano

Los datos del catálogo están dentro de `index.html`, en la función `seed()`, como una lista de
llamadas `efa({...})`. Para cambiar algo:

1. Editá la EFA que corresponda.
2. Subí en uno el número de versión: buscá `DB.datosV` y aumentá el valor en **los tres lugares**
   donde aparece. Si no lo subís, los navegadores que ya tienen datos guardados no ven el cambio.
3. Guardá y subí el archivo.

## Qué queda fuera del repositorio

El `.gitignore` bloquea:

- Las planillas descargadas (`.xlsx`, `.csv`).
- Cualquier archivo con listados de alumnos, inscriptos o acreditados.
