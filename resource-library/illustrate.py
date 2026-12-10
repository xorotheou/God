"""Generate the GOD editorial vector collection from original drawings."""
import html
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "visual-assets/library"
IVORY, PAPER, GOLD, INK = "#faf6eb", "#eadfc6", "#a47d38", "#28241e"
LICENCE = "visual-assets/LICENSE.md"
ASSETS = []

# All drawings use a 64 by 64 drafting grid.
ICONS = """
open-book|M32 17Q18 7 6 13V50Q19 45 32 54Q45 45 58 50V13Q46 7 32 17V54M12 22Q20 20 26 24M38 24Q44 20 52 22
closed-book|M14 8H50V55H15Q8 55 8 49V14Q8 8 14 8ZM16 8V48M8 49Q8 44 14 44H50M23 18H42M23 24H36
scroll|M17 50H48Q55 50 55 43H25Q25 50 17 50Q10 50 10 43V15Q10 8 17 8H48Q55 8 55 15H48V43M17 8Q24 8 24 15H11M20 24H39M20 31H39
quill|M10 55Q17 33 46 12M18 45Q6 29 28 18Q44 11 56 7Q56 25 44 34L38 34L38 39Q27 46 18 45Z
tablet|M12 8H44L52 16V56H12ZM44 8V17H52M19 26H44M19 34H41M19 42H32
candle|M25 25H39V54H25ZM22 54H42M32 25V17M32 17C21 14 33 6 33 3C42 13 40 16 32 17Z
lantern|M21 21H43L48 52H16ZM25 21V13Q32 4 39 13V21M18 55H46M32 45C26 43 32 36 32 34Q39 42 32 45Z
oil-lamp|M10 37Q27 35 38 40Q51 40 55 31V43Q50 53 24 53Q12 51 10 37ZM22 37Q29 28 37 36M52 31Q45 25 53 16Q61 24 52 31Z
flame|M33 5C35 24 55 28 53 44C50 65 15 62 12 44C10 33 22 22 22 18Q22 31 27 32Q24 21 33 5ZM29 55C20 47 29 42 33 35C39 44 43 52 36 56
sun|M32 4V14M32 50V60M4 32H14M50 32H60M12 12L19 19M45 45L52 52M12 52L19 45M45 19L52 12M46 32A14 14 0 1 1 18 32A14 14 0 1 1 46 32
crescent|M45 52A23 23 0 1 1 29 8Q17 28 31 42Q37 49 45 52ZM46 14L48 20L54 21L49 25L50 31L45 27L39 30L41 24L37 19L43 19Z
north-star|M32 3L37 25L60 32L37 39L32 61L27 39L4 32L27 25Z
comet|M48 38A10 10 0 1 1 29 45A10 10 0 1 1 48 38ZM8 10L32 30M19 9L40 29M8 23L26 39
horizon|M4 42H60M8 50H56M16 57H48M17 42A15 15 0 0 1 47 42M32 9V17M10 25L15 30M54 25L49 30
mountain|M4 54L26 16L38 38L46 24L60 54ZM20 26L26 31L32 26
river|M8 54C72 51 3 35 35 26C54 21 47 15 36 12M18 59C82 55 18 34 41 30C63 20 52 12 47 9
water-drop|M32 7C22 23 14 34 14 44A18 18 0 0 0 50 44C50 34 42 23 32 7ZM22 44Q22 52 30 54
ocean|M3 29Q11 19 19 29T35 29T51 29Q56 24 61 29M3 40Q11 30 19 40T35 40T51 40Q56 35 61 40M3 51Q11 41 19 51T35 51T51 51Q56 46 61 51
tree|M32 58V31M32 44L43 33M32 39L23 31M13 44C4 36 8 27 15 23C12 15 18 7 27 9C33 2 45 8 45 15C56 16 59 29 53 35C55 44 43 49 36 45M20 59H44
olive|M15 54L47 10M24 43Q9 41 14 29Q27 28 26 40M32 32Q22 29 24 17Q34 16 36 25M32 34Q34 20 48 23Q47 37 32 34M21 49Q34 39 43 45Q38 56 21 49
seed|M32 56V31Q31 14 15 13Q13 30 32 35Q36 17 51 17Q52 32 32 39M15 56H49
lotus|M32 50Q7 49 5 31Q16 30 23 38Q19 22 32 10Q45 22 41 38Q48 30 59 31Q57 49 32 50ZM32 50Q20 40 32 27Q44 40 32 50
sheaf|M32 57V18M20 54L15 24M44 54L49 24M14 41L50 44M32 20Q23 15 32 6Q41 15 32 20M18 34Q9 32 9 23Q17 21 18 34M46 34Q55 32 55 23Q47 21 46 34
bell|M10 45H54L48 39V24A16 16 0 0 0 16 24V39ZM26 51Q32 61 38 51M32 8V5
gong|M7 56V8H57V56M3 56H15M49 56H61M21 8V18M43 8V18M47 35A15 15 0 1 1 17 35A15 15 0 1 1 47 35M32 31V39
drum|M51 18A19 7 0 1 1 13 18A19 7 0 1 1 51 18ZM13 18V46A19 7 0 0 0 51 46V18M17 23L26 50L32 25L38 50L47 23
lyre|M32 54Q15 54 12 40L8 16Q9 6 19 14Q16 25 18 33Q22 40 32 40Q42 40 46 33Q48 25 45 14Q55 6 56 16L52 40Q49 54 32 54ZM12 19H52M25 19V37M32 19V40M39 19V37
spiral|M53 41C47 60 17 61 10 41C3 23 19 7 36 10C50 13 55 31 44 40C34 48 22 42 22 31C22 23 32 20 37 25C42 30 37 36 32 34
hourglass|M15 8H49M15 56H49M19 8V17Q19 23 32 32Q45 23 45 17V8M32 32Q19 41 19 47V56M32 32Q45 41 45 47V56M22 51L32 42L42 51
calendar|M10 14H54V54H10ZM10 24H54M20 9V19M44 9V19M19 32H24M30 32H35M41 32H46M19 42H24M30 42H35
compass|M55 32A23 23 0 1 1 9 32A23 23 0 1 1 55 32ZM42 22L37 37L22 42L27 27ZM27 27L37 37
scale|M32 9V54M18 55H46M10 20H54M14 20L5 42H23ZM50 20L41 42H59ZM27 12L32 7L37 12
bowl|M8 28H56Q53 49 32 49Q11 49 8 28ZM20 53H44M13 34H51
chalice|M17 9H47V24Q47 39 32 39Q17 39 17 24ZM32 39V53M21 55H43M17 17H47
offering|M5 45Q13 42 19 45L27 47L51 38Q57 36 59 41L35 55L23 56L9 51M20 34Q17 24 29 20Q39 15 45 24Q48 31 39 36L29 40Z
jar|M22 10H42V17H22ZM24 17C24 22 15 24 15 34V50Q15 56 22 56H42Q49 56 49 50V34C49 24 40 22 40 17M16 38H48
vase|M22 9H42M25 9L27 24Q15 32 17 44Q19 54 25 56H39Q45 54 47 44Q49 32 37 24L39 9M19 38H45
incense|M10 43H54Q51 53 32 53Q13 53 10 43ZM16 57H48M22 43L46 27M42 25Q48 21 43 17Q39 13 45 8M49 27Q55 22 52 16
beads|M29 52C6 50 6 13 32 11C58 13 58 50 35 52M32 11V17M16 18L20 23M11 30H17M16 44L21 40M48 18L44 23M53 30H47M48 44L43 40M32 50V60
veil|M8 14H56M12 15V49Q19 46 26 52V15M38 15V52Q45 46 52 49V15
sanctuary|M4 22L32 8L60 22ZM11 27H53M14 27V49M25 27V49M39 27V49M50 27V49M8 50H56M5 56H59
archway|M12 57V30A20 20 0 0 1 52 30V57M22 57V30A10 10 0 0 1 42 30V57M7 57H57M14 21L23 25M50 21L41 25M32 10V20
dome|M8 54H56V34H8ZM12 34Q12 13 32 10Q52 13 52 34M32 10V5M27 54V43Q32 36 37 43V54
stupa|M8 54H56V47H8ZM14 47Q14 29 32 27Q50 29 50 47M32 27V8M24 23H40M27 18H37M30 13H34
torii|M7 12Q20 20 32 15Q44 20 57 12M10 18H54M12 26H52M18 18L15 55M46 18L49 55M32 18V27
pyramid|M4 54L30 12L60 54ZM30 12L36 54M12 43H52M19 32H44
tower|M19 56H45L42 20L32 9L22 20ZM22 22H42M19 48H45M28 34V28H36V34M32 9V5
door|M11 56H53M16 56V15H48V56M23 56V22H41V56ZM35 39H37
bridge|M3 46H14Q21 27 32 27Q43 27 50 46H61M3 35H16Q25 18 32 18Q39 18 48 35H61M8 35V46M56 35V46M22 27L25 32M42 27L39 32
path|M17 59C17 43 47 44 47 32C47 19 28 24 28 14M34 59C34 50 54 46 54 32C54 15 35 18 35 10M9 10L15 6L20 12
knot|M17 16C6 16 6 31 18 31H46C58 31 58 47 46 47C35 47 32 39 32 32V15C32 5 17 5 17 16ZM47 16C47 5 32 5 32 15M47 16Q47 31 35 32M29 32Q17 32 17 47C17 58 32 58 32 47V41
diamond|M32 5L59 32L32 59L5 32ZM32 17L47 32L32 47L17 32ZM32 25V39M25 32H39
interlocking-rings|M37 32A15 15 0 1 1 7 32A15 15 0 1 1 37 32ZM57 32A15 15 0 1 1 27 32A15 15 0 1 1 57 32Z
wheel|M55 32A23 23 0 1 1 9 32A23 23 0 1 1 55 32ZM32 9V55M9 32H55M16 16L48 48M16 48L48 16M38 32A6 6 0 1 1 26 32A6 6 0 1 1 38 32
open-circle|M48 13A23 23 0 1 0 55 40M53 22V22.3
witness-eye|M4 32Q16 18 32 18T60 32Q48 46 32 46T4 32ZM41 32A9 9 0 1 1 23 32A9 9 0 1 1 41 32
hand|M10 34L20 43V24Q20 20 24 20Q28 20 28 24V12Q28 7 32 7Q36 7 36 12V24Q36 17 40 17Q44 17 44 23V27Q44 23 48 23Q52 23 52 28V39Q52 46 45 53V58H27V53Q18 48 10 40Z
footsteps|M19 47C10 44 11 33 18 28C28 25 33 43 27 48ZM17 51Q24 50 26 56Q24 61 18 58ZM39 26C30 23 32 12 39 7C49 3 54 22 47 27ZM37 30Q44 28 47 34Q45 39 39 37Z
mask|M10 14Q32 9 54 14V35Q49 48 32 55Q15 48 10 35ZM17 24Q23 20 29 26Q22 31 17 24ZM35 26Q41 20 47 24Q42 31 35 26ZM24 39Q32 46 40 39
mirror|M46 26A14 18 0 1 1 18 26A14 18 0 1 1 46 26ZM32 44V58M26 58H38M23 26L34 15M25 34L39 20
key|M29 24A12 12 0 1 1 5 24A12 12 0 1 1 29 24ZM29 24H56V37H48V32H41V37H34V25
thread|M8 38C15 9 43 54 48 32C50 22 31 23 37 39C40 47 54 45 59 55M5 41L23 13M21 15L25 9
seal|M46 30A14 14 0 1 1 18 30A14 14 0 1 1 46 30ZM24 43L18 57L28 53L32 58L36 44M40 43L49 55L41 54M26 30L30 34L38 26
vault|M11 53V30Q11 12 32 8Q53 12 53 30V53ZM21 53V31Q21 20 32 18Q43 20 43 31V53M9 57H55
""".strip()

DRAWINGS = dict(line.split("|", 1) for line in ICONS.splitlines())


def path(d, stroke=INK, fill="none", width=1.8):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'


def circle(x, y, radius, fill, stroke="none", width=1):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def rect(x, y, width, height, fill, stroke="none"):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{fill}" stroke="{stroke}"/>'


def line(x1, y1, x2, y2, stroke=GOLD, width=1):
    return path(f"M{x1} {y1}L{x2} {y2}", stroke, width=width)


def text(value, x, y, size, fill=INK, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}">{html.escape(value)}</text>')


def group(body, transform, **attrs):
    extra = ''.join(f' {k}="{v}"' for k,v in attrs.items())
    return f'<g transform="{transform}"{extra}>{body}</g>'


def emit(kind, slug, name, width, height, body, usage):
    directory = OUT / kind
    directory.mkdir(parents=True, exist_ok=True)
    file = directory / f"{slug}.svg"
    file.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">\n'
        f'<title id="title">{html.escape(name)}</title>\n{body}\n</svg>\n', encoding="utf-8")
    ASSETS.append(dict(id=f"{kind}/{slug}", path=str(file.relative_to(ROOT)), category=kind,
                       title=name, width=width, height=height, format="SVG", usage=usage,
                       licence=LICENCE, provenance="Original GOD vector art"))


def geometry(petals, style, radius=145):
    art = circle(0, 0, radius + 24, "none", GOLD, .8)
    art += circle(0, 0, radius + 17, "none", GOLD, .5)
    art += circle(0, 0, 9, GOLD)
    for i in range(petals):
        angle = i * 360 / petals
        if style == "petal":
            motif = path(f"M0 0 Q{-radius*.56} {-radius*.66} 0 {-radius}"
                         f"Q{radius*.56} {-radius*.66} 0 0 Z", GOLD, width=1.25)
        elif style == "orbit":
            motif = circle(0, -radius*.48, radius*.48, "none", GOLD, 1.15)
        elif style == "compass":
            motif = path(f"M0 {-radius} L{-radius*.10} {-radius*.35} L0 0 "
                         f"L{radius*.10} {-radius*.35} Z", GOLD, PAPER, 1)
        elif style == "lattice":
            motif = path(f"M0 {-radius}L{-radius*.38} {-radius*.48}L0 {-radius*.17}"
                         f"L{radius*.38} {-radius*.48}Z", INK, width=1.15)
        elif style == "arc":
            motif = path(f"M0 {-radius} Q{-radius*.43} {-radius*.20} {radius*.30} {-radius*.12}"
                         f"Q{radius*.64} {-radius*.37} 0 {-radius}Z", GOLD, width=1.35)
        else:
            motif = path(f"M{-radius*.2} {-radius*.45}L0 {-radius}L{radius*.2} {-radius*.45}"
                         f"L0 {-radius*.59}Z", INK, PAPER, 1)
        art += group(motif, f"rotate({angle:.3f})")
    return art


def border(w, h, m):
    art = rect(m, m, w-2*m, h-2*m, "none", GOLD)
    art += rect(m+7, m+7, w-2*m-14, h-2*m-14, "none", GOLD)
    for x, y, turn in ((m,m,0),(w-m,m,90),(w-m,h-m,180),(m,h-m,270)):
        glyph = path("M0 26V0H26M4 19V4H19M0 0L13 13", GOLD)
        art += group(glyph, f"translate({x} {y}) rotate({turn})")
    return art


LANDSCAPES = [
    ("Mist over the pilgrim pass","mountain","path"), ("Low tide at the offering shore","water","cairn"),
    ("River of lanterns","water","lanterns"), ("Sunrise above the cedar grove","forest","sun"),
    ("Solstice on the high plateau","desert","stones"), ("Moonrise at the salt flats","water","moon"),
    ("Cypress walk after rain","forest","path"), ("A field of votive stones","desert","cairn"),
    ("Island beneath the comet","water","island"), ("Terraces of the autumn pilgrimage","mountain","stairs"),
    ("The quiet estuary","water","reeds"), ("Firelight on the basalt plain","desert","lanterns"),
    ("Cloud garden above the valley","mountain","reeds"), ("Long shadow of the standing stones","desert","stones"),
    ("Wellspring under two trees","forest","well"), ("Before dawn at the meditation lake","water","moon"),
    ("Seacliff procession","mountain","path"), ("Night over the winter crossing","forest","bridge"),
    ("Wind through the prayer meadow","forest","flags"), ("The last star over the dunes","desert","star"),
]
RELIEF = {
    "mountain":[(0, 248),(105,194),(204,89),(263,138),(343,233),(454,139),(557,105),(690,210),(820,176),(960,218)],
    "water":[(0, 226),(130,207),(230,197),(316,202),(401,229),(516,192),(669,202),(780,179),(960,231)],
    "forest":[(0, 194),(155,155),(285,188),(420,201),(520,170),(650,140),(780,195),(960,170)],
    "desert":[(0, 207),(160,249),(278,210),(459,154),(580,175),(710,219),(810,178),(960,170)],
}
PALETTES = [
    ("#f8e9c7","#e4c28a","#c8b089","#95876b","#625c4e","#3c3a30"),
    ("#f4eee0","#d8d2bb","#b1a994","#8a8775","#605e53","#33342e"),
    ("#efe1c9","#ceaa7d","#b8916f","#8e735a","#685443","#40362d"),
    ("#f2e7cb","#d6bc8b","#aa9e7e","#80765b","#555747","#353d34"),
    ("#dfd9cf","#b8b2a1","#9e9787","#77766e","#565752","#333633"),
]


def landscape(index, terrain, feature):
    rng = random.Random(1776 + index * 19)
    sky, horizon, far, mid, front, dark = PALETTES[index % len(PALETTES)]
    sun_x = rng.randint(155, 805)
    sun_y = rng.randint(73, 147)
    art = ('<defs><linearGradient id="sky" x2="0" y2="1">'
           f'<stop stop-color="{sky}"/><stop offset="1" stop-color="{horizon}"/></linearGradient></defs>')
    art += rect(0,0,960,540,"url(#sky)")
    art += circle(sun_x,sun_y,rng.randint(35,65),"#fff2cb")
    if feature == "moon":
        art += circle(sun_x+20,sun_y-13,42,sky)
    for i in range(9):
        x,y = rng.randint(50,890),rng.randint(32,152)
        art += line(x,y,x+rng.randint(30,80),y,"#fff1d2",.7)
    for layer, colour in enumerate((far,mid,front)):
        points = [(x,y+layer*62+rng.randint(-22,22)) for x,y in RELIEF[terrain]]
        first, *rest = points
        d = f"M{first[0]} {first[1]}" + "".join(f"L{x} {y}" for x,y in rest)
        art += path(d+"V550H0Z", "none", colour)
        for i in range(18):
            x = rng.randint(0,930)
            p = rng.randint(300,535)
            if p > 345+layer*39:
                art += line(x,p,x+rng.randint(5,45),p+1,dark,.38)
    if terrain == "water":
        art += path("M0 349Q240 341 480 366T960 361V550H0Z","none",mid)
        for i in range(38):
            y=rng.randint(357,535)
            x=rng.randint(0,960)
            art += line(x,y,x+rng.randint(12,86),y,horizon if i%4==0 else far,.65)
    if terrain == "forest":
        for i in range(17):
            x, y, height = rng.randint(10,945), rng.randint(310,482), rng.randint(28,114)
            art += path(f"M{x} {y}l14 0l-7 {-height}Z","none",dark)
    if feature in ("path","stairs","bridge"):
        art += path("M293 540Q482 445 499 364Q518 321 590 284Q548 347 532 382Q544 435 688 540Z",
                    "none",PAPER)
        if feature=="stairs":
            for y in range(391,538,13):
                art += line(544-(y-390)*1.48,y,540+(y-390)*.88,y,front,1.3)
        if feature=="bridge":
            art += path("M272 424Q443 401 646 432M278 412Q451 388 650 419",dark,width=6)
    elif feature in ("stones","cairn"):
        for i in range(4 if feature=="stones" else 2):
            x = 340+i*85
            h = rng.randint(28,102)
            art += path(f"M{x} 423l8 {-h}l22 -15l21 11l9 {h+4}Z",dark,mid,2)
    elif feature=="lanterns":
        for i in range(7):
            x=176+i*93
            y=402+int(math.sin(i)*28)
            art += circle(x,y,10,"#f7d789")+circle(x,y,4,INK)
    elif feature=="island":
        art += path("M309 390L396 350Q460 297 532 362L651 390Z","none",dark)
    elif feature in ("well","reeds"):
        if feature=="well":
            art += path("M408 448V387Q480 356 552 387V448Q480 467 408 448Z",dark,PAPER,2)
            art += path("M408 387Q480 423 552 387",dark,width=3)
        for i in range(20):
            x=rng.randint(260,700)
            art += path(f"M{x} 505q-2 -31 {rng.randint(-18,20)} {-rng.randint(35,95)}",dark,width=1.3)
    elif feature=="flags":
        art += path("M220 481L220 322Q490 390 746 321V481",dark,width=2)
        for x in range(248,719,38):
            y=322+round(30*math.sin(math.pi*(x-220)/526))
            art += path(f"M{x} {y}l25 4l-17 23Z",dark,horizon,1)
    elif feature=="star":
        art += group(path(DRAWINGS["north-star"],GOLD,PAPER),"translate(736 64) scale(.6)")
    return art


SANCTUARIES = [
    ("Cliffside colonnade","pediment",5), ("Round sanctuary at evening","dome",3),
    ("Cloister of the east wind","arcade",6), ("The stepped observatory","terrace",4),
    ("Shrine among the reeds","gable",3), ("Sanctuary of the shared table","gable",5),
    ("The blue hour minaret garden","towers",2), ("Hilltop reliquary","stupa",1),
    ("Court of the full moon","dome",5), ("The nine bays","arcade",9),
    ("The sandstone pilgrimage gate","gate",3), ("Descending court of candles","terrace",6),
    ("Hidden chapel in the grove","tower",1), ("The twin towers of the rain","towers",3),
    ("The assembly on the promontory","pediment",8), ("Hillside vault","vault",3),
    ("Open cloister under stars","arcade",5), ("Timber shrine of the narrow valley","gable",4),
    ("The stone sanctuary of the west bank","gate",5), ("East-facing meditation dome","stupa",2),
]


def sanctuary(index, form, bays):
    art = landscape(index+29,("mountain","water","desert","forest")[index%4],"sun")
    masonry = "#e7d8b8"
    x,y,w,h = 285-index%3*12,398,390+index%3*24,125
    for i in range(4):
        art += rect(x-45+i*9,y+33-i*8,w+90-i*18,7,PAPER,INK)
    if form == "terrace":
        for i in range(bays):
            inset = i*22
            art += rect(x+inset,y-28*(i+1),w-2*inset,30,masonry,INK)
        art += path(f"M{x+w/2-35} {y+10}l24 {-28*bays-10}h22l24 {28*bays+10}Z",INK,PAPER,1)
        return art
    art += rect(x,y-h,w,h,masonry,INK)
    if form == "pediment":
        art += path(f"M{x-20} {y-h}L{x+w/2} {y-h-83}L{x+w+20} {y-h}Z",INK,GOLD,2)
        art += path(f"M{x+12} {y-h-8}L{x+w/2} {y-h-67}L{x+w-12} {y-h-8}Z",INK,PAPER,1)
    elif form in ("dome","stupa","vault"):
        rr=w*.34
        art += path(f"M{x+w/2-rr} {y-h}Q{x+w/2-rr} {y-h-87} {x+w/2} {y-h-107}"
                    f"Q{x+w/2+rr} {y-h-87} {x+w/2+rr} {y-h}Z",INK,GOLD,2)
        for i in range(-2,3):
            art += path(f"M{x+w/2+i*rr/3} {y-h}Q{x+w/2+i*rr/2} {y-h-69} {x+w/2} {y-h-107}",INK,width=.9)
        art += line(x+w/2,y-h-136,x+w/2,y-h-108,INK,2.1)
    elif form == "gable":
        for i in range(3):
            py=y-h-i*32
            art += path(f"M{x-35+i*29} {py}Q{x+w/2-74} {py-13} {x+w/2} {py-53}"
                        f"Q{x+w/2+74} {py-13} {x+w+35-i*29} {py}Z",INK,GOLD,2)
    elif form in ("tower","towers"):
        centers=(x+w/2,) if form=="tower" else (x+41,x+w-41)
        for cx in centers:
            art += rect(cx-26,y-h-86,52,h+86,PAPER,INK)
            art += path(f"M{cx-36} {y-h-86}L{cx} {y-h-142}L{cx+36} {y-h-86}Z",INK,GOLD,2)
            art += rect(cx-6,y-h-61,12,23,INK)
    elif form == "gate":
        art += rect(x-18,y-h-14,w+36,7,GOLD,INK)
        art += path(f"M{x-19} {y-h-47}Q{x+w/2} {y-h-28} {x+w+19} {y-h-47}"
                    f"L{x+w+12} {y-h-32}H{x-12}Z",INK,GOLD,2)
    gap=w/(bays+1)
    for i in range(1,bays+1):
        cx=x+i*gap
        a=min(gap*.29,34)
        art += path(f"M{cx-a} {y}v-{h*.53}q{a} -{a*2} {a*2} 0V{y}Z",INK,INK)
        art += path(f"M{cx-a-5} {y-2}v-{h*.53}q{a+5} -{(a+5)*2} {(a+5)*2} 0V{y-2}",GOLD,width=2)
    for j in range(6):
        art += line(x,y-j*13,x+w,y-j*13,INK,.38)
    return art


OBJECTS = [
    ("vellum-folio","open-book","Ruled leaves open on a low lectern."),
    ("bronze-offering-bowl","bowl","A shallow bowl with a broad foot."),
    ("cypress-incense-holder","incense","A vessel supporting a single incense stick."),
    ("votive-oil-lamp","oil-lamp","A small reservoir with a raised wick."),
    ("guild-seal","seal","A round pendant seal and folded ribbons."),
    ("pilgrim-staff","key","A turned handle and a long shaft, imagined as a wayfarer’s key."),
    ("silver-ritual-cup","chalice","A tall stem and an empty ceremonial cup."),
    ("clay-storage-jar","jar","A narrow neck and a lid on a gently rounded jar."),
    ("temple-bell","bell","A hanging bell with its clapper exposed."),
    ("prayer-strand","beads","A loop with a pendant terminal bead."),
    ("memory-mirror","mirror","A handled mirror with light crossing its face."),
    ("wrapped-scroll","scroll","A rolled sheet with a loose lower edge."),
    ("carved-tablet","tablet","An inscribed stone tablet with a beveled corner."),
    ("festival-drum","drum","A tensioned drum with zigzag lacing."),
    ("reed-vase","vase","An empty vase with a narrow neck and rounded body."),
    ("star-lantern","lantern","A handled lantern with a visible flame."),
    ("compass-dial","compass","A needle suspended in a round frame."),
    ("harvest-sheaf","sheaf","Three bound stems from a harvest offering."),
    ("bridge-lyre","lyre","A small string instrument bearing curved arms."),
    ("veil-on-rod","veil","Two panels of cloth held apart on a straight rod."),
]


def object_art(index, icon):
    ground = rect(0,0,680,600,IVORY)
    ground += circle(340,269,199,PAPER,GOLD,.7)
    ground += circle(340,269,180,"none",GOLD,.6)
    ground += path("M107 455Q340 413 573 455Q498 502 340 502Q182 502 107 455Z", "none","#e0d0ab")
    ground += rect(180,457,320,20,INK)+rect(198,450,284,7,GOLD)
    for i in range(18):
        x=145+i*23
        ground += line(x,516,x+11,521,GOLD,.55)
    drawing = path(DRAWINGS[icon],GOLD,PAPER,1.25)
    ground += group(drawing, f"translate({149+(index%3-1)*12} 77) scale(6)")
    ground += group(path(DRAWINGS[icon],INK,width=.55), f"translate({149+(index%3-1)*12} 77) scale(6)")
    return ground + border(680,600,24)


def slug(name):
    return name.lower().replace("’","").replace(" ","-")


def produce():
    ASSETS.clear()
    for name,drawing in DRAWINGS.items():
        emit("icons",name,name.replace("-"," ").capitalize(),64,64,path(drawing),
             "Line icon for a labeled tool, collection or concept; transparent background.")
    styles=("petal","orbit","compass","lattice","arc","facet")
    for style in styles:
        for count in (5,6,8,10,12):
            emit("geometry",f"{style}-{count}",f"{count}-fold {style} study",400,400,
                 rect(0,0,400,400,IVORY)+group(geometry(count,style),"translate(200 200)"),
                 "Decorative geometry for section openers, endpapers and backgrounds.")
    for i,(name,terrain,feature) in enumerate(LANDSCAPES):
        emit("landscapes",slug(name),name,960,540,landscape(i,terrain,feature),
             f"Editorial landscape, {terrain} setting with {feature}; use as atmospheric fiction or abstract scenery.")
    for i,(name,form,bays) in enumerate(SANCTUARIES):
        emit("sanctuaries",slug(name),name,960,540,sanctuary(i,form,bays),
             "Original imagined sanctuary; use as an editorial setting or fictional architectural reference.")
    for i,(name,icon,alt) in enumerate(OBJECTS):
        emit("objects",name,name.replace("-"," ").capitalize(),680,600,object_art(i,icon),alt)
    for i,(motif,drawing) in enumerate(list(DRAWINGS.items())[0:60:4]):
        dark = i%3==1
        paper = INK if dark else IVORY
        foreground = IVORY if dark else INK
        center = 276 if i%2==0 else 313
        art = rect(0,0,600,900,paper)+border(600,900,31)
        art += group(geometry(5+i%8,styles[i%6],123),f"translate(300 {center})")
        art += group(path(drawing,GOLD,width=2.1),f"translate(262 {center-38}) scale(1.18)")
        art += line(215,499,385,499,GOLD,1.2)
        art += text("Scripture title",300,572,38,foreground,"middle")
        art += text("Edition · Author",300,627,21,foreground,"middle")
        art += text("GOD LIBRARY",300,817,12,GOLD,"middle")
        emit("covers",motif,f"{motif.replace('-',' ').capitalize()} scripture cover",600,900,art,
             "Editable 2:3 front cover. Replace SVG title and edition text before publication.")
    for i,name in enumerate(("Library","Theology","Scripture","Doctrine","Publishing","History",
                            "Ritual","Calendar","Symbols","Governance","Sources","Traditions")):
        name_,terrain,feature = LANDSCAPES[i]
        art=rect(0,0,1200,320,IVORY)
        art+=('<defs><clipPath id="window"><path d="M653 0H1200V320H572Z"/></clipPath></defs>'
              f'<g clip-path="url(#window)">{group(landscape(i,terrain,feature),"translate(491 -5) scale(.75)")}</g>')
        art+=line(652,0,572,320,GOLD,1.8)+line(60,106,143,106,GOLD,2)
        art+=text(name,60,185,54)
        emit("banners",name.lower(),f"{name} editorial banner",1200,320,art,
             "Wide section banner with an editable heading and a clipped scene.")
    for i,(name,drawing) in enumerate(list(DRAWINGS.items())[2:62:6]):
        art=rect(0,0,880,376,IVORY)+border(880,376,21)
        for j in range(4):
            art += group(geometry(5+i%6,styles[(i+j)%6],55),f"translate({125+210*j} 119)")
            art += group(path(drawing,INK),f"translate({101+210*j} 95) scale(.75)")
        for j in range(10):
            x=62+j*84
            art += group(path(drawing,GOLD),f"translate({x} 250) scale(.6)")
            if j<9:
                art += line(x+42,270,x+82,270,GOLD,.9)
        emit("ornaments",name,f"{name.replace('-',' ').capitalize()} manuscript ornaments",880,376,art,
             "Collection of four medallions and a reusable running ornament.")
    from collections import Counter
    counts = dict(Counter(asset["category"] for asset in ASSETS))
    (OUT.parent/"manifest.json").write_text(json.dumps(dict(counts=counts,assets=ASSETS),ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(counts))


if __name__ == "__main__":
    produce()
