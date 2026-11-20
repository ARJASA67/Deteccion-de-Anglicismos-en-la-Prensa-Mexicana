# -*- coding: utf-8 -*-
"""
lexico_anglicismos.py
=====================
Lexico de anglicismos no asimilados para prensa en espanol, organizado por
dominio, mas un detector que combina tres senales:

  1. Lista cerrada (este lexico), con sus variantes de plural.
  2. Patrones ortograficos ajenos al espanol.
  3. Filtro de falsos amigos: palabras que cumplen el patron pero son espanolas.

La lista sale de los dominios que la literatura reporta como mas permeables
al prestamo en prensa (tecnologia, deportes, negocios, espectaculos, moda)
y de los anglicismos documentados en COALAS y el Observatorio Lazaro.

Uso:
    from lexico_anglicismos import ANGLICISMOS, detectar, FORMAS
    hits = detectar(texto)
"""

import re
import unicodedata

# ---------------------------------------------------------------- el lexico

ANGLICISMOS = {

"tecnologia": """
influencer influencers youtuber youtubers streamer streamers gamer gamers prompt prompts deepfake deepfakes smartwatch wearable wearables 
app application backup banner blog blogger bluetooth bot browser bug chat chip
click cloud cookie cracker dashboard data default desktop display download
driver ebook email feed firewall firmware flash gadget gamer gaming geek
hacker hardware hashtag hosting hotspot input interfaz internet joystick
kit laptop link login logout mail malware meme modem mouse netbook newsletter
notebook offline online password pc phishing pixel player plugin podcast post
printer ransomware reset roaming router scanner screenshot scroll server setup
share site smartphone smartwatch software spam stalker startup stream streaming
streamer tablet tech template thread troll tweet twittear upgrade upload user
username viral web webcam webinar widget wifi wireless
""",

"negocios": """
unicornio pitch roadmap deadline onboarding outsourcing freelance freelancer stakeholder networking 
benchmark board boom branding briefing broker business cash ceo cfo coach
coaching commodity compliance consulting core coworking crowdfunding
deadline deal default delivery dumping ecommerce equity feedback franchising
freelance holding input insight joint lobby lobbying management manager
marketing marketplace meeting merchandising networking offshore outlet
outsourcing partner performance pitch portfolio pricing rating ranking
retail roadshow sponsor sponsoring stakeholder startup stock target
ticket timing trader trading unicorn venture workshop
""",

"deportes": """
wildcard dunk slam pitcheo closer catcher linebacker touchdown 
ace amateur back ball basket beisbol bicampeon birdie bodyboard bogey boxeo
break bullpen bunker caddie catcher clinch club coach corner crack crawl
cross derby doping draft dribbling drive dunk eagle fair fairway fan fitness
football forward foul free fullback fumble game green hat hattrick
hit hobby hockey home homerun inning jab jersey jogging jonron juggling
kick kickboxing knockout lob maratonista match mitin nocaut offside out
paddle passing penalty pitcher play playoff playoffs press pressing
punch putt quarterback racket rally referee ring round rugby runner running
score scouting scrum set setter shoot short shorts skate skateboard ski
slam smash snowboard soccer spike sponsor sprint squash staff stop strike
surf surfing sweeper swing tackle team tenis tie time touchdown trainer
trekking trial try umpire uppercut volley wedge windsurf workout yoga
""",

"espectaculos": """
backstage cameo spoiler spoilers crossover remake biopic sitcom soundtrack playlist tracklist comeback 
backstage ballet band blockbuster boy box boyband cameo casting cast
celebrity charts clip club comic cosplay cover crossover crooner demo disc dj documental drag dubstep electro fandom fanzine film flashback
funk gag glam groupie grunge hip hit hop indie jam jazz jingle look making
mix musical new noise nominee off opening performance playback playlist
pop premiere prime punk rap rapero reality remake remix rock rocker set
setlist show showman sitcom sketch soul soundtrack spin spoiler stand
standup star streaming thriller top trailer tribute tour underground videoclip
western
""",

"moda_estilo": """
after afterwork beauty blazer body boots boutique brunch burger
cardigan casual catering chef chic cocktail coffee cool cupcake denim
detox diet eyeliner fashion fit fitness food foodie gloss glam gourmet
grill gym jeans jet legging lifting light lifestyle lounge lunch makeup
nude outfit overol panty piercing pub relax resort runway scooter shampoo
shopping short showroom slim smoking snack sneaker sommelier spa sport
stand street stress suite sweater tattoo tip top trend trendy
tupper vintage waffle wellness
""",

"sociedad_general": """
backup baby bebe best boom brother bullying bypass camping caravan
check clown copyright country crack crash default escort establishment
feeling flyer full gap gay gender ghosting hall hall handicap hobby
impasse jet kit know lifting lobby lunch mall marketing mobbing
mall nickname nominee off okay parking penthouse performance
picnic ping pink planning poster privacy reality record relax
resort revival rally rock role selfie set sexy shock show single
sketch slogan snob spot spray staff stand standard star stop
stress suite summit sweater swinger target team teen test thriller
ticket tour trailer trending trick tip underground vip walkman
whisky wifi workshop zapping zoom
""",
}

# ---------------------------------------------------------------- variantes

def _variantes(base):
    """Plural ingles y espanol: app -> apps; look -> looks; show -> shows."""
    v = {base}
    if base.endswith(("s", "x", "z", "ch", "sh")):
        v.add(base + "es")
    else:
        v.add(base + "s")
    return v


FORMAS = set()
POR_DOMINIO = {}

for dom, bloque in ANGLICISMOS.items():
    bases = [w for w in bloque.split() if w]
    formas = set()
    for b in bases:
        formas |= _variantes(b)
    POR_DOMINIO[dom] = formas
    FORMAS |= formas


# ---------------------------------------------------------------- falsos amigos
# Palabras espanolas legitimas que la lista o los patrones capturarian mal.
# Sin este filtro la precision se desploma.

FALSOS_AMIGOS = set("""
goles futbol fútbol beisbol béisbol basquetbol voleibol tenis boxeo
estres estrés estandar estándar escaner escáner escanear
mitin mitines nocaut jonron jonrón maratonista bicampeon bicampeón
lider líder lideres líderes futbolista futbolistas
club clubes clubs bar bares taxi taxis bebe bebés chef chefs
interfaz internet web webs email emails correo
documental documentales musical musicales viral virales
gourmet carnet chalet ballet buffet
chocolate jitomate aguacate coyote
""".split())

# NOTA conceptual: 'show', 'rock', 'tour', 'fan', 'top', 'vip', 'set' NO son
# falsos amigos. Conservan su grafia inglesa, asi que son exactamente los
# prestamos no asimilados que el proyecto estudia. En cambio 'gol', 'futbol',
# 'estres' o 'escaner' ya se adaptaron a la ortografia espanola y quedan
# fuera del objeto de estudio.

# ---------------------------------------------------------------- patrones
# Secuencias graficas que el espanol no genera por si mismo.

PATRONES = [
    # Secuencias que el espanol no genera por si mismo. Cada una se eligio
    # midiendo falsos positivos contra el corpus real: los patrones que
    # capturaban palabras espanolas comunes se descartaron.
    (r"\w+ing$",        "terminacion -ing"),     # streaming, marketing
    (r"sh",             "digrafo sh"),           # show, flash, shock
    (r"ck",             "digrafo ck"),           # rock, hacker, clicking
    (r"^w[aeiou]",      "w inicial"),            # web, wifi, workshop
    (r"tt",             "consonante doble tt"),  # twitter, cottage
    (r"ff",             "consonante doble ff"),  # staff, offside
    (r"ss$",            "doble s final"),        # stress, business
    (r"^kn",            "grupo kn"),             # know, knockout
    (r"ght",            "grupo ght"),            # light, highlight
    (r"(?<!c)(?<!cr)(?<!r)oo", "vocal doble oo"),  # boom, cool
    (r"^\w*[aeiou]w$",  "w final"),              # draw, crew
]

# Prefijos espanoles que generan 'oo' o dobles sin ser prestamo.
PREFIJOS_ES = ("co", "micro", "macro", "bio", "zoo", "proto", "neo", "pro")

# DESCARTADOS tras medirlos contra el corpus, por destruir la precision:
#   r"\w+y$"     -> hay, muy, hoy, ley, rey, soy, voy, estoy  (263+226+204 hits)
#   r"\w+ee\w+"  -> leer, creer, proveedores, veedor
#   r"\w+ph\w*"  -> nombres propios sobre todo

REGEX_PATRONES = [(re.compile(p, re.I), nombre) for p, nombre in PATRONES]

TOKEN = re.compile(r"[a-záéíóúüñ][a-záéíóúüñ'\-]*", re.I)


def _sin_tilde(w):
    return "".join(c for c in unicodedata.normalize("NFD", w)
                   if unicodedata.category(c) != "Mn")


# Nombres propios: se aprenden del corpus, no se enumeran a mano.
# Un token que SIEMPRE aparece con mayuscula inicial (y no solo por ir
# despues de un punto) es casi seguro un nombre propio: Sheinbaum,
# Washington, Trudy, Bloomberg. Sin este filtro inundan los patrones.
MARCAS = set("""
twitter facebook instagram tiktok youtube whatsapp telegram netflix spotify
google apple amazon microsoft android iphone ipad windows linux netflix
disney hbo paramount prime uber didi rappi airbnb spotify twitch
won will king queen jackson smith jones watts megawatts kilowatts gigawatts
""".split())

NOMBRES_PROPIOS = set()


def aprender_nombres_propios(textos, umbral=0.80, min_ocurrencias=2):
    """
    Llenar NOMBRES_PROPIOS a partir del corpus, antes de detectar.
    umbral = proporcion de apariciones con mayuscula para considerarlo propio.
    """
    may, tot = {}, {}
    for t in textos:
        # se ignora el token que abre oracion, que lleva mayuscula por regla
        for m in re.finditer(r"(?<![.!?\u00bf\u00a1]\s)(?<!^)([A-Za-z\u00c1\u00c9\u00cd\u00d3\u00da\u00d1\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1][\w\u00c1\u00c9\u00cd\u00d3\u00da\u00d1\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1'\-]*)", t):
            w = m.group(1)
            k = w.lower()
            tot[k] = tot.get(k, 0) + 1
            if w[0].isupper():
                may[k] = may.get(k, 0) + 1
    NOMBRES_PROPIOS.clear()
    for k, n in tot.items():
        if n >= min_ocurrencias and may.get(k, 0) / n >= umbral:
            NOMBRES_PROPIOS.add(k)
    return NOMBRES_PROPIOS


def clasificar(palabra):
    """
    Devuelve (es_candidato, razon).
    'lista'  = aparece en el lexico
    'patron:<nombre>' = cumple un patron ortografico
    None     = no es candidato
    """
    w = palabra.lower().strip("'-")

    if len(w) < 3:
        return False, None

    # con tilde o eñe: espanol casi con seguridad
    if any(c in w for c in "áéíóúüñ"):
        return False, None

    if w in FALSOS_AMIGOS:
        return False, None

    if w in NOMBRES_PROPIOS:
        return False, None

    # fragmentos de URL y protocolo, no son lexico
    if w in ("http", "https", "www", "com", "mx", "html", "php"):
        return False, None

    # marcas, plataformas y divisas: nombres propios, no prestamos lexicos
    if w in MARCAS:
        return False, None

    # un prefijo culto espanol delante de la secuencia rara la explica
    if any(w.startswith(p) and len(w) > len(p) + 3 for p in PREFIJOS_ES):
        if w not in FORMAS:
            return False, None

    if w in FORMAS:
        return True, "lista"

    for rx, nombre in REGEX_PATRONES:
        if rx.search(w):
            return True, f"patron:{nombre}"

    return False, None


def detectar(texto, solo_lista=False):
    """Devuelve lista de (palabra, razon) para cada token candidato."""
    hits = []
    for m in TOKEN.finditer(texto):
        w = m.group(0)
        ok, razon = clasificar(w)
        if ok and (not solo_lista or razon == "lista"):
            hits.append((w.lower(), razon))
    return hits


def dominio_de(palabra):
    w = palabra.lower()
    for dom, formas in POR_DOMINIO.items():
        if w in formas:
            return dom
    return None


if __name__ == "__main__":
    print(f"Dominios:        {len(ANGLICISMOS)}")
    for d, f in POR_DOMINIO.items():
        print(f"  {d:<20}{len(f):>5} formas")
    print(f"Formas totales:  {len(FORMAS):,}")
    print(f"Falsos amigos:   {len(FALSOS_AMIGOS)}")
    print(f"Patrones:        {len(PATRONES)}")
