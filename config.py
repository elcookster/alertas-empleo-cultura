"""Configuración de fuentes y palabras clave para las alertas de empleo cultural."""

# Palabras clave de alta relevancia (suman +3 puntos cada una)
HIGH_RELEVANCE_KEYWORDS = [
    "història de l'art",
    "historia del arte",
    "historiador",
    "historiadora",
    "patrimoni",
    "patrimonio",
    "mediació cultural",
    "mediacion cultural",
    "mediador cultural",
    "mediadora cultural",
    "gestió cultural",
    "gestion cultural",
    "gestor cultural",
    "gestora cultural",
    "catalogació",
    "catalogacion",
    "conservació",
    "conservacion",
    "comissariat",
    "comisariado",
    "curador",
    "curadora",
    "museu",
    "museo",
    "museologia",
    "museografia",
    "galeria d'art",
    "galeria de arte",
    "gallery assistant",
    "subhasta",
    "subasta",
    "audioguies",
    "audioguias",
    "atenció al visitant",
    "atencion al visitante",
    "educador de museu",
    "educadora de museu",
    "educador cultural",
    "educadora cultural",
]

# Palabras clave complementarias (suman +1 punto cada una)
MEDIUM_RELEVANCE_KEYWORDS = [
    "cultura",
    "cultural",
    "exposició",
    "exposicion",
    "exposicions",
    "exposiciones",
    "artístic",
    "artistico",
    "artística",
    "artistica",
    "guia",
    "guía",
    "visites guiades",
    "visitas guiadas",
    "dinamització",
    "dinamizacion",
    "arxiu",
    "archivo",
    "documentació",
    "documentacion",
    "registre",
    "registro",
    "col·lecció",
    "coleccion",
    "fundació",
    "fundacion",
    "teatre",
    "festival",
    "públics",
    "publicos",
    "sala",
    "taquilla",
    "taquilles",
    "turisme cultural",
    "turismo cultural",
    "italià",
    "italiano",
    "pràctiques",
    "practicas",
    "beca",
    "borsa de treball",
    "bolsa de trabajo",
]

# Palabras clave que indican claramente que la oferta NO encaja con el perfil
NEGATIVE_KEYWORDS = [
    "neteja",
    "limpieza",
    "manteniment",
    "mantenimiento",
    "electricista",
    "lampista",
    "fontanero",
    "cuiner",
    "cocinero",
    "cambrer",
    "camarero",
    "vigilant de seguretat",
    "vigilante de seguridad",
    "informàtic",
    "informatico",
    "desenvolupador",
    "desarrollador",
    "programador",
    "enginyer",
    "ingeniero",
    "comptable",
    "contable",
    "advocat",
    "abogado",
    "infermer",
    "enfermero",
    "metge",
    "medico",
    "arquitecte tècnic",
    "aparejador",
    "conductor",
    "xofer",
    "chofer",
    "magatzem",
    "almacen",
    "policia local",
    "bomber",
]

# Puntuación mínima para considerar una oferta relevante
MIN_RELEVANCE_SCORE = 2

# Fuentes públicas de empleo cultural en Barcelona y Cataluña
# Tipo "html": analiza enlaces/tarjetas de páginas públicas de empleo
# Tipo "rss": lee feeds RSS (p. ej. Google News filtrado por dominio o tema)
SOURCES = [
    # --- Asociaciones y empresas de gestión cultural ---
    {
        "name": "APGCC (Borsa de Treball Gestió Cultural)",
        "type": "html",
        "url": "https://www.apgcc.cat/borsa-de-treball/",
        "require_job_context": False,
    },
    {
        "name": "MagmaCultura (Ofertes de feina)",
        "type": "html",
        "url": "https://magmacultura.com/ca/treballa-amb-nosaltres/",
        "require_job_context": False,
    },
    {
        "name": "Ciut'art (Treballa amb nosaltres)",
        "type": "html",
        "url": "https://www.ciutart.com/treballa-amb-nosaltres/",
        "require_job_context": False,
    },
    # --- Grandes Museos y Fundaciones de Barcelona ---
    {
        "name": "MNAC (Ofertes de treball)",
        "type": "html",
        "url": "https://www.museunacional.cat/ca/treballa-amb-nosaltres",
        "require_job_context": False,
    },
    {
        "name": "MACBA (Treballa amb nosaltres)",
        "type": "html",
        "url": "https://www.macba.cat/ca/el-macba/treballa-amb-nosaltres/",
        "require_job_context": False,
    },
    {
        "name": "CCCB (Ofertes de feina)",
        "type": "html",
        "url": "https://www.cccb.org/ca/el-cccb/treballa-amb-nosaltres",
        "require_job_context": False,
    },
    {
        "name": "Fundació Joan Miró (Treballa amb nosaltres)",
        "type": "html",
        "url": "https://www.fmirobcn.org/ca/fundacio/treballa-amb-nosaltres/",
        "require_job_context": False,
    },
    {
        "name": "Museu Picasso Barcelona (Ofertes)",
        "type": "html",
        "url": "https://museupicassobcn.cat/ca/el-museu/treballa-amb-nosaltres",
        "require_job_context": False,
    },
    {
        "name": "Fundació Catalunya La Pedrera (Treballa amb nosaltres)",
        "type": "html",
        "url": "https://www.fundaciocatalunya-lapedrera.com/ca/treballa-amb-nosaltres",
        "require_job_context": False,
    },
    {
        "name": "Palau de la Música Catalana (Treballa amb nosaltres)",
        "type": "html",
        "url": "https://www.palaumusica.cat/ca/treballa-amb-nosaltres_23577",
        "require_job_context": False,
    },
    {
        "name": "Casa Batlló (Trabaja con nosotros)",
        "type": "html",
        "url": "https://www.casabatllo.es/trabaja-con-nosotros/",
        "require_job_context": False,
    },
    # --- LinkedIn e InfoJobs (vía índice público RSS de Google) ---
    {
        "name": "LinkedIn · Museos, Patrimonio y Mediación (Barcelona)",
        "type": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=site:linkedin.com/jobs+(museu+OR+museo+OR+patrimoni+OR+patrimonio+OR+%22mediaci%C3%B3+cultural%22+OR+%22gesti%C3%B3+cultural%22)+Barcelona"
            "&hl=es&gl=ES&ceid=ES:es"
        ),
        "require_job_context": False,
    },
    {
        "name": "InfoJobs · Museos, Cultura y Arte (Barcelona)",
        "type": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=site:infojobs.net+(museu+OR+museo+OR+patrimoni+OR+patrimonio+OR+%22hist%C3%B2ria+de+l%27art%22+OR+%22gesti%C3%B3n+cultural%22+OR+guia)+Barcelona"
            "&hl=es&gl=ES&ceid=ES:es"
        ),
        "require_job_context": False,
    },
    # --- Sector Público (CIDO Diputació de Barcelona) vía RSS de Google News ---
    {
        "name": "CIDO Diputació de Barcelona (Museus i Patrimoni)",
        "type": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=site:cido.diba.cat+(museu+OR+patrimoni+OR+cultura+OR+%22gesti%C3%B3+cultural%22+OR+arxiu)"
            "&hl=ca&gl=ES&ceid=ES:ca"
        ),
        "require_job_context": False,
    },
    # --- Búsquedas RSS amplias de empleo cultural en Barcelona ---
    {
        "name": "Alertes Web: Ofertes Museus i Mediació Barcelona",
        "type": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=(%22oferta+de+feina%22+OR+%22borsa+de+treball%22+OR+%22convocat%C3%B2ria%22)"
            "+(museu+OR+patrimoni+OR+%22mediaci%C3%B3+cultural%22+OR+%22gesti%C3%B3+cultural%22)+Barcelona"
            "&hl=ca&gl=ES&ceid=ES:ca"
        ),
        "require_job_context": False,
    },
    {
        "name": "Alertes Web: Empleo Arte y Patrimonio Barcelona",
        "type": "rss",
        "url": (
            "https://news.google.com/rss/search?"
            "q=(%22oferta+de+empleo%22+OR+%22bolsa+de+trabajo%22+OR+vacante)"
            "+(%22historia+del+arte%22+OR+museo+OR+%22gesti%C3%B3n+cultural%22+OR+patrimonio)+Barcelona"
            "&hl=es&gl=ES&ceid=ES:es"
        ),
        "require_job_context": False,
    },
]

# Enlaces rápidos para alertas nativas (se incluyen al pie del correo)
NATIVE_ALERT_LINKS = [
    (
        "LinkedIn · Museos y Mediación (Barcelona)",
        "https://www.linkedin.com/jobs/search/?keywords=(%22mediaci%C3%B3%20cultural%22%20OR%20%22atenci%C3%B3%20al%20visitant%22%20OR%20museu%20OR%20patrimoni)%20&location=Barcelona%2C%20Catalu%C3%B1a%2C%20Espa%C3%B1a",
    ),
    (
        "LinkedIn · Gestión Cultural y Galerías (Barcelona)",
        "https://www.linkedin.com/jobs/search/?keywords=(%22gesti%C3%B3%20cultural%22%20OR%20%22gesti%C3%B3n%20cultural%22%20OR%20%22gallery%20assistant%22%20OR%20%22hist%C3%B2ria%20de%20l%27art%22)&location=Barcelona%2C%20Catalu%C3%B1a%2C%20Espa%C3%B1a",
    ),
    (
        "InfoJobs · Cultura y Museos (Barcelona)",
        "https://www.infojobs.net/jobsearch/search-results/list.xhtml?keyword=museo+cultura+patrimonio&provinceIds=9",
    ),
    (
        "Indeed · Historia del Arte y Museos (Barcelona)",
        "https://es.indeed.com/jobs?q=museo+OR+patrimonio+OR+%22gesti%C3%B3n+cultural%22+OR+%22mediaci%C3%B3n+cultural%22&l=Barcelona",
    ),
    (
        "CIDO Diputació de Barcelona (Bolsas públicas)",
        "https://cido.diba.cat/oposicions",
    ),
]
