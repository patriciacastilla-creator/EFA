# -*- coding: utf-8 -*-
"""Prepara la copia publica del sistema de EFAs.

Toma el index.html con los datos reales y devuelve una copia donde el personal
de la universidad aparece por su rol y no por su nombre:

  - cada docente a cargo pasa a ser "Responsable NN" con contacto.NN@efa.interno
  - la referente de la facultad, el decanato y Secretaria Academica van por su cargo
  - el dominio unpilar.edu.ar desaparece de todas las direcciones de correo
  - el ingreso queda marcado como copia de demostracion y no pide clave

Lo ultimo es a proposito. El archivo publicado esta a la vista de cualquiera, asi
que una clave escrita en el no protegeria nada: en vez de simular una puerta, la
copia dice en pantalla que es una demostracion. La clave del sistema en uso la
define la administracion desde el propio sistema y nunca queda escrita en ningun
archivo: se guarda solo su huella.

La numeracion se guarda en herramientas/numeracion.json, como huellas y no como
nombres, asi que "Responsable 07" es siempre la misma persona entre una copia y
la siguiente aunque se agregue gente o cambien de lugar las EFAs. Ese archivo
hay que versionarlo junto con la copia; si se pierde, la numeracion arranca de
cero y las etiquetas dejan de coincidir con las versiones anteriores.

Uso:
    python3 herramientas/anonimizar.py entrada.html salida.html

Codigos de salida:
    0  todo limpio, se escribio la copia
    2  se escribio la copia pero hay avisos que conviene revisar a mano
    1  no se escribio nada: quedaron direcciones reales

Criterio: ante la duda, REEMPLAZA. Todo lo que parezca nombre de persona se
reemplaza. Lo que no es una persona (eventos, lugares, areas, materias) tiene
que figurar en NO_PERSONAS; si el programa reemplaza algo que no era una
persona, lo avisa y hay que agregarlo a esa lista.
"""
import hashlib, io, json, os, re, secrets, sys, unicodedata

# Frases con mayusculas que NO son personas y quedan tal cual.
NO_PERSONAS = [
    # areas, instituciones y cargos
    'Secretaría Académica', 'Gestión Estudiantil', 'Mesa de Ayuda', 'Universidad Nacional',
    'Referente de EFAs', 'Decanato de', 'Secretaría de Extensión', 'Rectorado',
    'Facultad de Producción', 'Facultad de Ciencias', 'Facultad de Desarrollo',
    'Producción y Tecnología', 'Ciencias de la Salud', 'Desarrollo Humano',
    'Administración del sistema', 'Campus virtual', 'Aval de origen', 'Coordinación de',
    'Área de Gestión Ambiental', 'FAUBA', 'UBA', 'UNESCO',
    # sedes y aulas
    'Edificio Pellegrini', 'Parque Industrial', 'Anexo Centro', 'Montonera',
    # carreras, materias y categorias
    'Realización Audiovisual', 'Comunicación Digital', 'Cultura Digital', 'Diseño Web',
    'Gestión Ambiental', 'Gestión cultural', 'Gestión deportiva', 'Diseño del paisaje',
    'Automatización y Control', 'Biotecnología', 'Desarrollo de Software', 'Enfermería',
    'Psicología', 'Tecnología Alimentaria', 'Producción Audiovisual', 'Ciencia Abierta',
    'Inteligencia Artificial', 'Experiencias Formativas', 'Enfermedades Transmitidas',
    'Emergencias de la salud', 'Ciencia y Tecnología',
    # eventos, lugares y productos
    'Tecno Fidta', 'Expo Educativa', 'Fiestas Patronales', 'Congreso Argentino',
    'Seminario Internacional', 'Exposición Internacional', 'Red Compa', 'Google Meet',
    'Google Drive', 'SIU Guaraní', 'Bricolage Grotesque', 'IBM Plex Sans', 'IBM Plex Mono',
    'Seguimiento Catalogo', 'Buenos Aires', 'Mar del Plata',
    # textos de la interfaz y de los botones
    'Requiere Zoom', 'Tocá Guardar', 'Lista recibida', 'Acta abierta', 'Sin datos',
    'Ver más', 'Al día', 'Carga en', 'Solicitud de', 'Novedad', 'Discrepancia entre',
    # expositores externos de eventos publicos: no son personal de la universidad
    'Weston A. Fisher',
    # estudiantes de ejemplo: son ficticios y el codigo lo aclara
    'Tomás Aguirre', 'Joaquín Paz', 'Agustina Luna', 'Nicolás Herrera', 'Micaela Torres',
    'Julieta Ramos', 'Facundo Ríos',
]
# palabras en minuscula que delatan que un fragmento no es un nombre propio
CORTES = re.compile(r'\b(de|del|la|el|los|las|y|o|a|en|con|por|para|carrera|docente|'
                    r'designado|designada|coordinacion|coordinador|coordinadora|'
                    r'facultad|catedra|area|responsable|cargo|sistema|virtual|salud)\b')
# palabras castellanas que coinciden con el principio de un nombre de pila
NO_APODOS = {'ver', 'mar', 'sin', 'con', 'por', 'las', 'los', 'del', 'ano', 'sus', 'est',
             'par', 'pat', 'sol', 'luc', 'lau', 'car', 'cal', 'com', 'cur', 'gis', 'pab'}

esc = lambda t: ''.join(c if ord(c) < 128 else chr(92)+'u%04x' % ord(c) for c in t)
desesc = lambda t: re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), t)
sin_tildes = lambda t: unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode()

def reemplazar(s, viejo, nuevo):
    """Reemplaza el nombre en sus dos formas: con acentos y con escapes \\u00XX."""
    n = 0
    for forma in {viejo, esc(viejo)}:
        if forma and forma in s:
            n += s.count(forma)
            s = s.replace(forma, nuevo)
    return s, n

def es_nombre(frag):
    frag = frag.strip(' .,;:·-«»"')
    if not frag or CORTES.search(sin_tildes(frag).lower()):
        return False
    pal = frag.split()
    if not 2 <= len(pal) <= 4:
        return False
    for p in pal:
        if re.fullmatch(r'[A-ZÁÉÍÓÚÑ]\.', p):          # una inicial, como "M."
            continue
        if not re.fullmatch(r'[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+', p):
            return False
    return True

NUM = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'numeracion.json')

def huella(sal, nombre):
    """Identifica a una persona sin guardar su nombre."""
    return hashlib.sha256((sal + '|' + nombre).encode('utf-8')).hexdigest()[:16]

def cargar_numeracion():
    """El orden de los numeros, guardado como huellas y no como nombres.

    Asi "Responsable 07" sigue siendo la misma persona entre una copia y la
    siguiente, aunque se agregue gente o cambien de lugar las EFAs, y el archivo
    que se publica no revela a nadie."""
    try:
        reg = json.load(io.open(NUM, encoding='utf-8'))
        if isinstance(reg.get('sal'), str) and isinstance(reg.get('orden'), list):
            return reg
    except Exception:
        pass
    return {'sal': secrets.token_hex(16), 'orden': []}

def guardar_numeracion(reg):
    io.open(NUM, 'w', encoding='utf-8').write(
        json.dumps(reg, indent=1, ensure_ascii=False) + '\n')

def main(ent, sal):
    s = io.open(ent, encoding='utf-8').read()
    inf, dudas, avisos = [], [], []
    B = chr(92) + 'u00'

    # ---- 1. los tres cargos institucionales, por su rol ----
    cargos = []
    m = re.search(r"\{fac:'FPT', nombre:'([^']+)'\}", s)
    if m:
        cargos.append((desesc(m.group(1)), 'Referente de EFAs'))
        s = s.replace(m.group(0), "{fac:'FPT', nombre:'Referente de EFAs'}")
    else:
        dudas.append('No encontre el nombre de la referente de la facultad: revisar a mano.')

    m = re.search(r"const DECANOS = \{([^}]*)\};", s)
    if m:
        for cl, val in re.findall(r"(\w+):'([^']*)'", m.group(1)):
            if val.strip():
                cargos.append((desesc(val), 'Decanato de la facultad'))
        s = s.replace(m.group(0), "const DECANOS = {FPT:'', FCS:'', FDH:''};")
    else:
        dudas.append('No encontre la lista de decanatos: revisar a mano.')

    m = None
    for sa, pt in ((B + 'b7', 'Secretar' + B + 'eda Acad' + B + 'e9mica'), ('\u00b7', 'Secretaría Académica')):
        m = re.search(r"nombre:'([^']+)', cargo:'Referente de EFAs " + re.escape(sa) + ' ' + re.escape(pt) + r"'", s)
        if m:
            cargos.append((desesc(m.group(1)), 'Secretaría Académica'))
            s = s.replace(m.group(0), "nombre:'" + pt + "', cargo:'Referente de EFAs " + sa + ' ' + pt + "'")
            break
    if not m:
        dudas.append('No encontre el nombre de la referente de Secretaria Academica: revisar a mano.')

    for nom, rol in cargos:
        s, n = reemplazar(s, nom, rol)
        # el nombre tambien aparece entre parentesis: "Secretaria Academica (Nombre)"
        s = re.sub(r' \(' + re.escape(rol) + r'\)', '', s)
        inf.append('  %-36s -> %-24s (%d)' % (nom, rol, n))

    # ---- 2. se tapan las frases que no son personas, para no tocarlas ----
    escudo = {}
    for i, frase in enumerate(NO_PERSONAS):
        for forma in {frase, esc(frase)}:
            if forma in s:
                ll = '\x01%d_%d\x01' % (i, len(escudo))
                escudo[ll] = forma
                s = s.replace(forma, ll)

    # ---- 3. personas de los campos estructurados, en orden de aparicion ----
    personas = []
    for m in re.finditer(r"(?:docente|nombre):'([^']*)'", s):
        bruto = re.sub(r'\([^)]*\)', ' ', desesc(m.group(1)))
        for frag in re.split(r'\s+y\s+|,|·|/|;|\x01', bruto):
            frag = frag.strip()
            if es_nombre(frag) and frag not in personas:
                personas.append(frag)

    def marcar(lista):
        """Cambia cada nombre por una marca \x02N\x02, del mas largo al mas corto.
        La marca no contiene el nombre, asi que un nombre corto no puede volver a
        aparecer adentro de uno largo ya reemplazado."""
        for p in sorted(lista, key=len, reverse=True):
            yield p, personas.index(p)

    for p, i in marcar(personas):
        s, _ = reemplazar(s, p, '\x02%d\x02' % i)

    # ---- 4. nombres que solo aparecen en el texto de las notas ----
    pat = re.compile(r'\b[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?: [A-ZÁÉÍÓÚÑ]\.)?'
                     r'(?: [A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){1,2}\b')
    sueltos = []
    for m in pat.finditer(s):
        frag = m.group(0)
        if es_nombre(frag) and frag not in personas and frag not in sueltos:
            sueltos.append(frag)
    for p in sorted(sueltos, key=len, reverse=True):
        if p not in personas:
            personas.append(p)
        s, n = reemplazar(s, p, '\x02%d\x02' % personas.index(p))
        avisos.append('Nombre que solo aparece en una nota, lo reemplace igual: "%s" (%d vez/veces). '
                      'Si no es una persona, agregalo a NO_PERSONAS y volve a correr.' % (p, n))

    # ---- 5. se numeran, respetando la numeracion de las copias anteriores ----
    orden, vistos = [], set()
    for m in re.finditer(r'\x02(\d+)\x02', s):
        p = personas[int(m.group(1))]
        if p not in vistos:
            vistos.add(p); orden.append(p)
    for p in personas:                       # alguno puede no haber quedado en el texto
        if p not in vistos:
            vistos.add(p); orden.append(p)
    reg = cargar_numeracion()
    etiqueta = {}
    for p in orden:
        h = huella(reg['sal'], p)
        if h not in reg['orden']:
            reg['orden'].append(h)
            avisos.append('Persona nueva, le toco el numero %02d.' % len(reg['orden']))
        etiqueta[p] = 'Responsable %02d' % (reg['orden'].index(h) + 1)
    guardar_numeracion(reg)
    s = re.sub(r'\x02(\d+)\x02', lambda m: etiqueta[personas[int(m.group(1))]], s)
    for p in orden:
        inf.append('  %-36s -> %s' % (p, etiqueta[p]))

    # ---- 6. menciones por nombre de pila o apellido suelto ----
    for p in personas:
        for token in p.split():
            if len(token) < 4 or re.fullmatch(r'[A-ZÁÉÍÓÚÑ]\.', token):
                continue
            for forma in {token, esc(token)}:
                s, n = re.subn(r'\b' + re.escape(forma) + r'\b', etiqueta[p], s)
                if n:
                    inf.append('  %-36s -> %-24s (mencion suelta, %d)' % (token, etiqueta[p], n))

    # ---- 7. apodos dentro de las notas: "Emi" por "Emilia" ----
    notas = ' \x00 '.join(re.findall(r"notaInsc:'([^']*)'", s))
    apodos = []
    for p in personas:
        pila = p.split()[0]
        for largo in range(3, len(pila)):
            apodo = pila[:largo]
            if sin_tildes(apodo).lower() in NO_APODOS:
                continue
            if re.search(r'\b' + re.escape(apodo) + r'\b', notas):
                apodos.append((apodo, etiqueta[p], p))
    if apodos:
        def arreglar(m):
            txt = m.group(1)
            for apodo, et, _ in apodos:
                txt = re.sub(r'\b' + re.escape(apodo) + r'\b', et, txt)
            return "notaInsc:'" + txt + "'"
        s = re.sub(r"notaInsc:'([^']*)'", arreglar, s)
        for apodo, et, p in apodos:
            avisos.append('En las notas, "%s" parecia el apodo de %s y lo reemplace por su rol. '
                          'Si "%s" no era esa persona, agregalo a NO_APODOS.' % (apodo, p, apodo))

    # ---- 8. los correos ----
    personales = [c for c in sorted(set(re.findall(r'[A-Za-z0-9._%+-]+@unpilar\.edu\.ar', s)))
                  if not (c.split('@')[0] in ('ge.efa', 'admin.efa', 'rectorado', 'extension',
                                              'nombre.apellido', 'nombre')
                          or c.startswith(('coord.', 'decanato.', 'efa.')))]
    for i, c in enumerate(personales):
        nuevo = 'contacto.%02d@efa.interno' % (i + 1)
        s = s.replace(c, nuevo)
        inf.append('  %-36s -> %s' % (c, nuevo))
    s = s.replace('@unpilar.edu.ar', '@efa.interno')   # buzones de area y la funcion correoDe()

    # ---- 9. se destapan las frases protegidas ----
    for ll, forma in escudo.items():
        s = s.replace(ll, forma)

    # ---- 10. se marca como copia publica: el ingreso no pide clave ----
    if 'window.EFA_COPIA_PUBLICA = true' not in s:
        i = s.find('<script>')
        if i < 0:
            dudas.append('No encontre donde marcar la copia como publica: revisar a mano.')
        else:
            s = (s[:i] + '<script>/* Esta copia es publica: el ingreso no pide clave y lo dice '
                 'en pantalla. */\nwindow.EFA_COPIA_PUBLICA = true;</script>\n' + s[i:])

    # ---- 11. la nota que explica la copia ----
    nota = ('<!-- Copia publica. Los nombres y los correos del personal de la universidad\n'
            '     estan reemplazados por etiquetas de rol: cada docente a cargo figura como\n'
            '     "Responsable NN" con la direccion contacto.NN@efa.interno, y la referente,\n'
            '     el decanato y Secretaria Academica van por su cargo. El dominio efa.interno\n'
            '     no existe: ninguna direccion de este archivo recibe correo. La numeracion es\n'
            '     estable, asi que "Responsable 07" es siempre la misma persona. El sistema en\n'
            '     uso conserva los nombres y las direcciones reales.\n'
            '     Generado por herramientas/anonimizar.py -->\n')
    marca = '<title>Circuito EFA</title>\n'
    if marca in s and 'Copia publica' not in s:
        s = s.replace(marca, marca + nota, 1)

    # ---- 12. control final ----
    print('=== reemplazos ===')
    print('\n'.join(inf) if inf else '  (ninguno)')
    print('\n=== %d personas, %d correos personales ===' % (len(orden), len(personales)))
    quedan = set(re.findall(r'[A-Za-z0-9._%+-]+@unpilar\.edu\.ar', s))
    if '\x01' in s or '\x02' in s:
        dudas.append('Quedaron marcas internas en el archivo: hay un error en el programa.')
    if avisos:
        print('\n=== PARA QUE SEPAS (ya esta resuelto) ===')
        for a in avisos:
            print('  - ' + a)
    if dudas:
        print('\n=== REVISAR A MANO ANTES DE PUBLICAR ===')
        for d in dudas:
            print('  - ' + d)
    if quedan:
        print('\n*** NO ESCRIBI NADA: quedaron %d direcciones reales: %s' % (len(quedan), quedan))
        return 1
    io.open(sal, 'w', encoding='utf-8').write(s)
    print('\nEscrito: %s' % sal)
    print('Numeracion: %s' % NUM)
    return 2 if dudas else 0

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(1)
    sys.exit(main(sys.argv[1], sys.argv[2]))
