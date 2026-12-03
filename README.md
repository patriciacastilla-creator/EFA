# Circuito EFA — Universidad Nacional de Pilar

Prototipo del sistema de gestión de **EFAs (Experiencias Formativas Acreditables)** de la
Facultad de Producción y Tecnología.

Cubre las dos mitades del problema:

1. **La oferta.** El catálogo de EFAs de cada carrera, con los requisitos para los estudiantes,
   los créditos que otorga cada una y los recursos que pone la universidad (aula física, aula
   virtual, código en SIU Guaraní).
2. **El circuito.** El recorrido de cada propuesta desde que alguien la presenta hasta que queda
   acreditada, con las bandejas de trabajo de cada área y el seguimiento del estudiante.

---

## Cómo abrirlo

### Desde el navegador, sin instalar nada

Una vez que las **GitHub Pages** estén activadas (ver más abajo), el sistema se abre acá:

**https://patriciacastilla-creator.github.io/EFA/**

### Desde tu computadora

Descargá el archivo `index.html` y abrilo con doble clic. Funciona igual: es una sola página
que no necesita servidor ni base de datos instalada.

### Cómo activar las GitHub Pages (una sola vez, tres clics)

1. En este repositorio, entrá a **Settings** (la rueda dentada, arriba a la derecha).
2. En la columna izquierda, bajá hasta **Pages**.
3. En *Source* elegí **Deploy from a branch**; en *Branch* elegí **main** y la carpeta **/ (root)**.
4. Apretá **Save**.

GitHub tarda uno o dos minutos en publicarlo. Después, la dirección de arriba queda andando
para siempre, y cada vez que se actualice el `index.html` la página se actualiza sola.

---

## Qué hay en este repositorio

| Archivo | Qué es |
|---|---|
| `index.html` | **El sistema completo.** Una sola página con todo adentro: el código, los estilos y los datos del catálogo 2C 2026. |
| `docs/modelo-datos.md` | Qué datos guarda cada EFA, campo por campo. |
| `docs/roles-y-circuito.md` | Los diez pasos del circuito y qué área hace cada cosa. |
| `docs/como-actualizar.md` | Cómo entran los datos nuevos y cómo editarlos a mano. |
| `herramientas/anonimizar.py` | El programa que reemplaza nombres y correos por etiquetas de rol para armar esta copia. |
| `LICENSE` | Licencia MIT. |

---

## Cómo se entra al sistema

La pantalla de ingreso simula el acceso con la cuenta institucional de Google: elegís una
persona —escribiendo su correo o desde la lista de cuentas de ejemplo— y entrás con su rol,
viendo solamente lo que le corresponde.

> **Esta copia no pide clave, y es a propósito.**
> El sistema en uso tiene una clave de acceso, la misma para todos los roles y todas las
> cuentas, que define la administración desde el propio sistema. **No está escrita en ningún
> archivo**: el sistema guarda sólo una huella (SHA-256), que no se puede volver atrás, así que
> no la puede leer nadie, ni mirando el código.
>
> Esta copia, en cambio, está publicada para que se vea cómo funciona el circuito. Como el
> archivo queda a la vista de cualquiera, una clave escrita en él no protegería nada: en vez de
> simular una puerta, el ingreso dice en pantalla que es una demostración y te deja pasar.
>
> Conviene tener claro hasta dónde llega una clave en un prototipo así. El sistema corre entero
> en el navegador, sin servidor, así que la clave evita que alguien que llegue a la dirección se
> meta a tocar el circuito, pero no protege el archivo en sí: quien se lo descargue puede abrirlo
> por su cuenta. Para que el acceso sea realmente cerrado hace falta un servidor que verifique la
> identidad del otro lado, que es lo que en el sistema definitivo hace Google con la cuenta
> institucional.

Los roles son siete:

| Rol | Qué hace |
|---|---|
| **Solicitante** | Presenta la propuesta de EFA. |
| **Aval de origen** | El decanato, Rectorado o Extensión que avala la propuesta. |
| **Referente de facultad** | Revisa, eleva, difunde y acredita las EFAs de su facultad. |
| **Secretaría Académica** | Aprueba las propuestas y acredita las EFAs transversales a toda la universidad. |
| **Gestión Estudiantil** | Da de alta en SIU Guaraní, administra sedes y aulas, cierra la inscripción y carga los inscriptos. |
| **Mesa de Ayuda** | Crea las aulas virtuales y matricula a los estudiantes inscriptos. |
| **Administración del sistema** | Configura roles, permisos y el reparto de tareas entre áreas. |

Los estudiantes todavía no entran al sistema: se inscriben por **SIU Guaraní** y Gestión
Estudiantil carga el listado.

---

## Qué base de datos usa

**Ninguna instalada.** El prototipo guarda todo en el `localStorage` del navegador, que es la
memoria que cada navegador reserva para una página. Eso tiene dos consecuencias que conviene
tener claras:

- Los cambios que hacés quedan **en tu navegador**, no en un servidor. Si abrís el sistema en
  otra computadora, arranca con los datos del catálogo pero sin tus cambios.
- Para pasar a producción con varias personas trabajando a la vez hace falta una base de datos
  real (PostgreSQL es la opción natural) y un servidor. La estructura de datos ya está definida
  en `docs/modelo-datos.md` y se traduce casi uno a uno a tablas.

---

## Datos y privacidad

Este repositorio es público, así que **no contiene datos personales de nadie**: ni de estudiantes
ni del personal de la universidad.

**Estudiantes.** Los que aparecen en el sistema son **ficticios, con DNI inventados**, y están
ahí solamente para poder probar el circuito de punta a punta. De los listados reales de
inscriptos y acreditados se guarda únicamente el **número agregado** ("2 estudiantes entregaron
el informe"), nunca los nombres ni los documentos.

**Personal de la universidad.** Los nombres y los correos institucionales fueron reemplazados
por **etiquetas de rol**:

| En el sistema en uso | En esta copia |
|---|---|
| El nombre y el correo de cada docente a cargo | `Responsable 01` … `Responsable 22`, con `contacto.01@efa.interno` … |
| La referente de EFAs de la facultad | `Referente de EFAs` |
| El decanato | `Decanato de la facultad` |
| La referente de Secretaría Académica | `Secretaría Académica` |

El dominio `efa.interno` no existe: ninguna dirección de este repositorio recibe correo. También
se neutralizó la función que armaba el correo a partir del nombre, para que no reconstruya
direcciones reales. Y en las notas de seguimiento, las menciones por nombre de pila o por apodo
("lo sigue Emi") pasaron a decir el rol.

Esta sustitución **la hace un programa**, `herramientas/anonimizar.py`, cada vez que se actualiza
la copia. No es un trabajo manual del que alguien pueda olvidarse: si queda alguna dirección
real, el programa no escribe el archivo.

La numeración es **estable**: `Responsable 07` es siempre la misma persona en todas las EFAs
donde aparece y en todas las versiones de esta copia, así se puede seguir quién lleva qué sin
saber de quién se trata. El orden se guarda en `herramientas/numeracion.json`, que no contiene
nombres: solo huellas que permiten reconocer a la misma persona sin decir quién es.

**El sistema en uso conserva los nombres y las direcciones reales**, porque los necesita para
avisar a quién corresponde. Esta sustitución vale solamente para la copia publicada acá.

Lo único que queda son los enlaces al campus virtual de la universidad, que son direcciones
públicas y no datos de contacto.

El archivo `.gitignore` bloquea las planillas descargadas y cualquier listado de alumnos, para
que no se suban por accidente.

## Estado actual

- 37 EFAs del catálogo 2C 2026, cargadas desde las planillas reales de PyT y de las transversales.
- Cada EFA tiene una identificación única y fija (`EFA-2026-0001` y siguientes), y las que se
  repiten quedan numeradas por edición o por comisión.
- El año está partido en dos cuatrimestres (antes y después de agosto), con una vista de
  estadísticas para la referente de EFAs y la administración.
- Una tarea automática revisa las planillas todos los días, actualiza el sistema y después
  publica acá la copia con las etiquetas de rol, así las dos cosas quedan siempre iguales.
- El sistema en uso pide una clave de acceso que define la administración y que no queda
  escrita en ningún archivo: se guarda sólo su huella.

---

Prototipo desarrollado para la Facultad de Producción y Tecnología, Universidad Nacional de Pilar.
