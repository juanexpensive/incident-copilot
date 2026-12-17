import json
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 7
TOTAL = 500
OUT = Path(__file__).parent / "incidents.jsonl"

SCENARIOS = [
    (
        "vpn_caida",
        "Red",
        "VPN",
        "No conecta la VPN",
        [
            "No consigo conectar a la VPN desde casa, se queda en conectando",
            "La VPN corporativa da error 691 al autenticar",
            "El cliente VPN se desconecta cada pocos minutos y tengo que volver a entrar",
        ],
        [
            "Se actualizo el cliente VPN a la ultima version y se renovo el certificado del equipo.",
            "Se reinicio el servicio de acceso remoto en el servidor y se probo la conexion con el usuario.",
        ],
    ),
    (
        "cuenta_bloqueada",
        "Accesos",
        "Directorio activo",
        "Cuenta de usuario bloqueada",
        [
            "Mi usuario de Windows aparece bloqueado tras varios intentos fallidos",
            "No puedo iniciar sesion en el ordenador, dice que la cuenta esta bloqueada",
            "Despues de cambiar la clave el equipo me bloquea la cuenta constantemente",
        ],
        [
            "Se desbloqueo la cuenta en el directorio activo y se cerraron las sesiones antiguas con la clave vieja.",
            "Se desbloqueo la cuenta y se elimino la credencial guardada en el movil que provocaba los bloqueos.",
        ],
    ),
    (
        "contrasena_olvidada",
        "Accesos",
        "Portal del empleado",
        "Contrasena olvidada",
        [
            "He olvidado la contrasena del portal del empleado",
            "No recuerdo mi clave de acceso al portal y no me llega el enlace de recuperacion",
            "Necesito restablecer la contrasena del portal de nominas",
        ],
        [
            "Se restablecio la contrasena desde el panel de administracion y se envio una temporal.",
            "Se corrigio el correo del usuario en el portal y se reenvio el enlace de recuperacion.",
        ],
    ),
    (
        "alta_usuario",
        "Accesos",
        "Directorio activo",
        "Alta de nuevo empleado",
        [
            "Necesito crear los accesos para un empleado que empieza el lunes",
            "Hay que dar de alta a una persona nueva en los programas de la empresa",
            "Una incorporacion nueva no tiene usuario ni correo todavia",
        ],
        [
            "Se creo el usuario, el buzon y se asignaron los grupos de su departamento.",
            "Se dio de alta al empleado y se le entrego el equipo con los programas instalados.",
        ],
    ),
    (
        "impresora_atasco",
        "Hardware",
        "Impresoras",
        "La impresora no imprime",
        [
            "La impresora de la oficina no imprime y la cola de trabajos esta parada",
            "Sale error de papel atascado pero no hay papel dentro",
            "Los documentos se quedan en cola y no salen por la impresora",
        ],
        [
            "Se reinicio el servicio de cola de impresion y se limpiaron los trabajos atascados.",
            "Se limpio el rodillo de arrastre y se reinstalo el controlador de la impresora.",
        ],
    ),
    (
        "impresora_etiquetas",
        "Hardware",
        "Impresoras de etiquetas",
        "Etiquetas en blanco",
        [
            "La impresora de etiquetas del almacen saca las etiquetas en blanco",
            "Las etiquetas salen con rayas o muy claras",
            "La impresora termica no avanza bien el rollo y salen desplazadas",
        ],
        [
            "Se cambio el rollo por uno termico compatible y se calibro el sensor de etiquetas.",
            "Se limpio el cabezal termico y se ajusto la temperatura de impresion.",
        ],
    ),
    (
        "navision_bloqueo",
        "Aplicaciones",
        "Navision",
        "Registro bloqueado en Navision",
        [
            "Navision indica que otro usuario esta modificando el registro y no puedo guardar",
            "Error de bloqueo al registrar un albaran en Navision",
            "Navision se queda colgado al contabilizar y no responde",
        ],
        [
            "Se cerraron las sesiones huerfanas en el servidor y se libero el bloqueo de la tabla.",
            "Se reinicio el servicio de Navision y se pidio a los usuarios que volvieran a entrar.",
        ],
    ),
    (
        "navision_permisos",
        "Aplicaciones",
        "Navision",
        "Permisos en Navision",
        [
            "Navision dice que no tengo permisos para abrir la ficha de clientes",
            "Me da error de falta de permiso al registrar un pedido",
            "Un usuario no ve el menu de compras en Navision",
        ],
        [
            "Se asigno al usuario el conjunto de permisos que le faltaba y se pidio reabrir la sesion.",
            "Se corrigio el perfil de la empresa y se actualizaron los permisos del usuario.",
        ],
    ),
    (
        "correo_buzon_lleno",
        "Correo",
        "Outlook",
        "Buzon de correo lleno",
        [
            "Outlook indica que el buzon esta lleno y no puedo enviar mensajes",
            "No recibo correos nuevos desde ayer por la tarde",
            "Me aparece un aviso de cuota excedida en el correo",
        ],
        [
            "Se archivaron los correos antiguos y se amplio la cuota del buzon.",
            "Se vacio la carpeta de elementos eliminados y se activo el archivado automatico.",
        ],
    ),
    (
        "correo_spam",
        "Correo",
        "Outlook",
        "Correos legitimos en spam",
        [
            "Los correos de un cliente importante llegan a la carpeta de spam",
            "No me llegan los mensajes de un proveedor y parece que los bloquean",
            "Facturas de un proveedor van a correo no deseado",
        ],
        [
            "Se anadio el dominio del remitente a la lista de remitentes seguros del filtro.",
            "Se revisaron los registros SPF del remitente y se libero el mensaje retenido.",
        ],
    ),
    (
        "wifi_lento",
        "Red",
        "Wifi",
        "Wifi lento o inestable",
        [
            "El wifi de la nave va muy lento por las tardes",
            "Se corta la conexion inalambrica en el taller cada pocos minutos",
            "En la zona de carga no hay cobertura estable",
        ],
        [
            "Se cambio el canal del punto de acceso y se reinicio el equipo.",
            "Se sustituyo el punto de acceso defectuoso y se reubico para mejorar la cobertura.",
        ],
    ),
    (
        "pc_lento",
        "Hardware",
        "Equipos",
        "Equipo muy lento",
        [
            "El ordenador tarda mas de cinco minutos en arrancar",
            "Todo va muy lento y el disco esta al cien por cien",
            "El portatil se queda congelado al abrir varios programas",
        ],
        [
            "Se desactivaron programas de inicio innecesarios y se sustituyo el disco por un SSD.",
            "Se ampliaron los gigas de memoria y se limpiaron los archivos temporales.",
        ],
    ),
    (
        "pantalla_azul",
        "Hardware",
        "Equipos",
        "Pantalla azul",
        [
            "El equipo se reinicia solo y aparece una pantalla azul",
            "Windows muestra un error critico y se apaga durante el trabajo",
            "Pantallazo azul al conectar un dispositivo USB",
        ],
        [
            "Se actualizo el controlador de la grafica y se reviso el volcado de memoria.",
            "Se detecto un modulo de memoria defectuoso y se sustituyo.",
        ],
    ),
    (
        "monitor_sin_senal",
        "Hardware",
        "Equipos",
        "Monitor sin senal",
        [
            "El monitor se queda sin senal de forma intermitente",
            "La pantalla parpadea y se pone negra unos segundos",
            "El segundo monitor no se detecta al conectar el portatil",
        ],
        [
            "Se sustituyo el cable HDMI que estaba danado y se probo con otro puerto.",
            "Se actualizo el controlador de video y se reconfiguro la deteccion de pantallas.",
        ],
    ),
    (
        "lector_qr",
        "Hardware",
        "Lectores",
        "Lector de codigos no lee",
        [
            "El lector de codigos QR no lee las etiquetas del almacen",
            "La pistola de codigos de barras no responde al apuntar",
            "El lector lee pero no escribe el codigo en la aplicacion",
        ],
        [
            "Se limpio la ventana del lector y se reconfiguro el modo de emulacion de teclado.",
            "Se sustituyo el lector por uno nuevo y se cargo la configuracion de la empresa.",
        ],
    ),
    (
        "escaner_no_detectado",
        "Hardware",
        "Escaneres",
        "Escaner no detectado",
        [
            "El escaner no aparece en el equipo y no puedo digitalizar documentos",
            "Al pulsar escanear dice que no encuentra el dispositivo",
            "El escaner de documentos se desconecta solo",
        ],
        [
            "Se cambio el cable USB y se reinstalo el controlador del escaner.",
            "Se probo otro puerto USB y se desactivo el ahorro de energia del puerto.",
        ],
    ),
    (
        "ocr_ilegible",
        "Aplicaciones",
        "Lectura de albaranes",
        "Albaran no reconocido",
        [
            "El sistema no reconoce el texto de algunos albaranes escaneados",
            "Los albaranes borrosos se quedan pendientes de revision manual",
            "La lectura automatica de documentos falla con papeles arrugados",
        ],
        [
            "Se repitio el escaneo a 300 ppp y se limpio el cristal del escaner.",
            "Se ajusto el contraste en el preproceso y se reprocesaron los documentos.",
        ],
    ),
    (
        "app_movil_sesion",
        "Aplicaciones",
        "App movil",
        "La app movil cierra sesion",
        [
            "La app movil de conductores me cierra la sesion cada vez que entro",
            "La aplicacion del telefono dice token caducado y no me deja pasar",
            "No consigo iniciar sesion en la app del movil aunque la clave es correcta",
        ],
        [
            "Se reinicio la sincronizacion de la cuenta y se reinstalo la aplicacion.",
            "Se corrigio la hora del telefono, que provocaba la caducidad del token.",
        ],
    ),
    (
        "app_movil_offline",
        "Aplicaciones",
        "App movil",
        "Documentos sin cobertura",
        [
            "Los documentos de la app no se ven cuando no hay cobertura",
            "El codigo QR de la app no carga en zonas sin internet",
            "La aplicacion pide conexion para abrir documentos ya descargados",
        ],
        [
            "Se forzo la descarga previa de los documentos y se amplio la cache de la aplicacion.",
            "Se actualizo la app a la version con modo sin conexion y se volvieron a descargar los datos.",
        ],
    ),
    (
        "sql_backup",
        "Servidores",
        "Base de datos",
        "Copia de seguridad fallida",
        [
            "La copia de seguridad nocturna de la base de datos ha fallado",
            "El trabajo de backup termino con error esta madrugada",
            "No hay copia reciente de la base de datos de produccion",
        ],
        [
            "Se libero espacio en el disco de destino y se relanzo el trabajo de copia.",
            "Se corrigieron los permisos de la cuenta de servicio y se verifico la restauracion.",
        ],
    ),
    (
        "disco_lleno",
        "Servidores",
        "Servidor de archivos",
        "Servidor sin espacio",
        [
            "El servidor de archivos se ha quedado sin espacio en disco",
            "No se pueden guardar documentos en la carpeta compartida",
            "La unidad de red esta al cien por cien de capacidad",
        ],
        [
            "Se depuraron las versiones antiguas de los archivos y se amplio el volumen.",
            "Se movieron los datos historicos a un almacenamiento secundario y se aplico una cuota por departamento.",
        ],
    ),
    (
        "api_lenta",
        "Aplicaciones",
        "API interna",
        "API interna lenta",
        [
            "La API interna tarda mucho en responder por las mananas",
            "Las pantallas de la aplicacion cargan despacio con muchos usuarios conectados",
            "Se producen tiempos de espera al consultar permisos",
        ],
        [
            "Se anadio un indice a la tabla principal y se redujo el numero de consultas por peticion.",
            "Se activo la cache de permisos en memoria y se ajusto el pool de conexiones.",
        ],
    ),
    (
        "certificado_caducado",
        "Servidores",
        "IIS",
        "Certificado caducado",
        [
            "El navegador avisa de que el certificado de la web interna ha caducado",
            "Aparece una advertencia de seguridad al abrir la aplicacion de la empresa",
            "Los equipos no confian en el certificado del servidor",
        ],
        [
            "Se renovo el certificado y se reinicio el sitio en IIS.",
            "Se instalo el nuevo certificado y se actualizo la cadena de confianza en los equipos.",
        ],
    ),
    (
        "iis_error_500",
        "Servidores",
        "IIS",
        "Error 500 en la web interna",
        [
            "La aplicacion web interna devuelve error 500 al abrirla",
            "Pagina en blanco con error interno del servidor desde esta manana",
            "La web de gestion muestra un error generico tras la actualizacion",
        ],
        [
            "Se reciclo el pool de aplicaciones y se corrigio la cadena de conexion a la base de datos.",
            "Se revirtio la ultima publicacion y se corrigio el archivo de configuracion.",
        ],
    ),
    (
        "telefono_ip",
        "Red",
        "Telefonia",
        "Telefono sin tono",
        [
            "El telefono de mesa no tiene tono",
            "El telefono IP no se registra y la pantalla dice sin servicio",
            "No puedo recibir llamadas en mi extension",
        ],
        [
            "Se reinicio el telefono y se reconfiguro el puerto del switch.",
            "Se asigno de nuevo la extension en la centralita y se actualizo el firmware.",
        ],
    ),
    (
        "teams_audio",
        "Aplicaciones",
        "Teams",
        "Sin audio en videollamadas",
        [
            "En las videollamadas de Teams no se me oye el microfono",
            "Los demas no me escuchan en las reuniones aunque el microfono funciona",
            "El audio de las videollamadas sale entrecortado",
        ],
        [
            "Se selecciono el dispositivo de audio correcto y se actualizo el controlador.",
            "Se revisaron los permisos de microfono de Windows y se reinicio la aplicacion.",
        ],
    ),
    (
        "excel_macro",
        "Aplicaciones",
        "Excel",
        "Archivo con macros bloqueado",
        [
            "Excel no abre el archivo con macros y dice que esta bloqueado",
            "Las macros de la hoja de calculo estan deshabilitadas por seguridad",
            "Un libro descargado del correo no deja ejecutar las macros",
        ],
        [
            "Se desbloqueo el archivo desde sus propiedades y se anadio la ruta a las ubicaciones de confianza.",
            "Se firmo digitalmente la macro y se ajusto la directiva de seguridad.",
        ],
    ),
    (
        "gps_vehiculo",
        "Flota",
        "GPS",
        "GPS sin posicion",
        [
            "El localizador GPS de una grua no envia posicion",
            "Un vehiculo aparece sin movimiento en el mapa aunque esta en ruta",
            "El dispositivo de seguimiento dejo de reportar ayer",
        ],
        [
            "Se reinicio el dispositivo y se renovo la tarjeta SIM del localizador.",
            "Se reviso la alimentacion del equipo en el vehiculo y se reconfiguro el intervalo de envio.",
        ],
    ),
    (
        "tacografo",
        "Flota",
        "Tacografo",
        "Descarga del tacografo",
        [
            "Error al descargar los datos del tacografo digital",
            "El lector de la tarjeta del conductor no descarga la actividad",
            "No se puede leer el archivo del tacografo en el programa de analisis",
        ],
        [
            "Se sustituyo el lector de tarjetas y se actualizo el software de descarga.",
            "Se renovo el certificado de la empresa en la herramienta y se repitio la descarga.",
        ],
    ),
    (
        "antivirus_bloqueo",
        "Seguridad",
        "Antivirus",
        "Antivirus bloquea la aplicacion",
        [
            "El antivirus bloquea nuestra aplicacion interna como amenaza",
            "Windows Defender pone en cuarentena el ejecutable de la empresa",
            "Tras la ultima actualizacion el antivirus impide abrir un programa de gestion",
        ],
        [
            "Se anadio una exclusion para la aplicacion en la consola del antivirus.",
            "Se envio el ejecutable como falso positivo y se anadio una exclusion temporal.",
        ],
    ),
]

COMPANIES = [
    "Transportes del Sur",
    "Gruas Andalucia",
    "Logistica Norte",
    "Maquinaria Pesada Sevilla",
    "Servicios Portuarios",
    "Montajes Especiales",
    "Almacenes Centrales",
    "Talleres Guadalquivir",
]
ROLES = [
    "un conductor",
    "una administrativa",
    "el responsable de almacen",
    "un mecanico",
    "la jefa de trafico",
    "un tecnico de campo",
    "el director de sede",
    "una comercial",
]
EXTRAS = [
    "Ocurre desde hace {n} dias.",
    "Afecta a {n} usuarios de la sede.",
    "Pasa sobre todo por la manana.",
    "Es urgente porque bloquea la operativa.",
    "No hubo cambios recientes que lo expliquen.",
    "Empezo despues de una actualizacion.",
    "Ya se intento reiniciar sin resultado.",
]


def build():
    rng = random.Random(SEED)
    incidents = []
    counts = [
        TOTAL // len(SCENARIOS) + (1 if i < TOTAL % len(SCENARIOS) else 0)
        for i in range(len(SCENARIOS))
    ]
    for (key, category, system, title, symptoms, resolutions), count in zip(SCENARIOS, counts):
        for _ in range(count):
            symptom = rng.choice(symptoms)
            extra = rng.choice(EXTRAS).format(n=rng.randint(1, 12))
            reporter = f"Reportado por {rng.choice(ROLES)} de {rng.choice(COMPANIES)}."
            resolution = (
                f"{rng.choice(resolutions)} Tiempo de resolucion: {rng.randint(10, 240)} minutos."
            )
            incidents.append(
                {
                    "scenario": key,
                    "title": title,
                    "description": f"{symptom}. {extra} {reporter}",
                    "resolution": resolution,
                    "category": category,
                    "system": system,
                    "status": rng.choice(["resuelta", "resuelta", "resuelta", "cerrada"]),
                    "created": (date(2025, 1, 1) + timedelta(days=rng.randint(0, 700))).isoformat(),
                }
            )
    rng.shuffle(incidents)
    return incidents


if __name__ == "__main__":
    rows = build()
    with OUT.open("w", encoding="ascii", newline="\n") as handle:
        for index, row in enumerate(rows, start=1):
            handle.write(json.dumps({"id": index, **row}) + "\n")
    print(f"{len(rows)} incidents written to {OUT}")
