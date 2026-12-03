# Modelo de datos

Hoy los datos viven en el `localStorage` del navegador. Esta es la estructura, lista para
traducirse a tablas si el prototipo pasa a una base de datos real.

## Una EFA

### Identificación
| Campo | Qué es |
|---|---|
| `id` | Número interno. |
| `ticket` | Identificación única y fija: `EFA-2026-0001`. **No cambia nunca.** |
| `codigo` | Código en SIU Guaraní (ej. `EFA09_3`). |
| `nombre` | Nombre de la EFA. Si se repite, lleva la edición o la comisión en el nombre. |
| `periodo` | Cuatrimestre del catálogo. |

### Quién la propone y a quiénes alcanza
| Campo | Qué es |
|---|---|
| `prop` | Quién la presenta. |
| `alcance` | `carrera`, `facultad` o `universidad`. |
| `fac` | Facultad (`FPT`, `FCS`, `FDH`). |
| `carreras` | Carreras que la acreditan. Vacío si es transversal. |
| `anios` | Años de la carrera a los que apunta. |
| `origen` | Quién da el aval: decanato, Rectorado, Extensión o Secretaría Académica. |
| `aval` | Resolución y quién avaló. |

### Qué otorga
| Campo | Qué es |
|---|---|
| `cat` | Categoría EFA (`EFA01` a `EFA09`). |
| `creditos` | Créditos que otorga. |
| `horasPres` / `horasAsinc` | Horas presenciales y asincrónicas. |
| `pyt` | Si computa como práctica profesional. |
| `acredita` | Qué se pide para acreditarla. |
| `requisitos` | Requisitos para el estudiante. |

### Cuándo y cómo
| Campo | Qué es |
|---|---|
| `modalidad` | `Presencial`, `Virtual` o `Híbrida`. |
| `inicio` / `fin` | Período de dictado. |
| `fechas` / `cronograma` | Encuentros puntuales, cuando no es un período continuo. |
| `horario` | Horario de los encuentros. |
| `encuentros` | Descripción del régimen de cursada. |
| `inscDesde` / `inscHasta` | Período de inscripción. |
| `cupo` | Cupo máximo. `0` significa sin tope. |
| `inscPor` | `siu` o `formulario`. |
| `apertura` | `inscripcion` o `solo_acreditacion`. |
| `tipoSIU` | Cómo se da de alta en el SIU. |

### Recursos de la universidad
| Campo | Qué es |
|---|---|
| `necesitaAula` | Si precisa aula física. |
| `sede` / `aula` / `aulaReq` | Sede y aula asignada, o la solicitada. |
| `requiereAulaVirtual` | Si precisa aula virtual. |
| `aulaVirtual` / `linkAula` | Estado y dirección del aula virtual. |
| `zoom` | Si precisa sala de videoconferencia. |

### Personas y seguimiento
| Campo | Qué es |
|---|---|
| `docente` / `docenteEmail` | Docente a cargo. |
| `contacto` | Nombre y correo de contacto. |
| `estado` | Estado actual del circuito. |
| `publicada` / `flyer` | Difusión. |
| `inscriptos` / `acreditar` / `acreditados` | **Solo cantidades agregadas.** Nunca nombres ni DNI. |
| `obs` / `motivoDevuelta` | Observaciones y motivo de una devolución. |
| `notaInsc` | Aclaraciones, datos que faltan en la planilla y discrepancias sin resolver. |
| `historial` | Quién hizo qué y cuándo. |

## Las otras tablas

- **Sedes y aulas** — nombre, sede, capacidad, equipamiento, si está activa. Las administra Gestión Estudiantil.
- **Categorías EFA** — las nueve categorías con sus códigos y créditos.
- **Carreras** — carrera, nombre, facultad.
- **Permisos** — qué puede hacer cada rol.
- **Tareas** — qué área se ocupa de cada paso del circuito.

## Si pasa a una base de datos real

PostgreSQL es la opción natural. El mapeo directo sería:

- `efas` — una fila por EFA, con los campos de arriba.
- `efa_carreras` — relación muchos a muchos entre EFAs y carreras.
- `efa_fechas` — los encuentros puntuales.
- `efa_historial` — el historial, una fila por movimiento.
- `aulas`, `sedes`, `categorias`, `carreras`, `usuarios`, `roles`, `permisos`.

Los listados nominales de inscriptos y acreditados tendrían que vivir en una tabla aparte, con
acceso restringido, y **no** en el repositorio.
