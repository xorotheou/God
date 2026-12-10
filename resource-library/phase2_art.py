"""Generate original ivory and gold illustrations for belief resources."""
import hashlib
import html
import json
from pathlib import Path

from illustrate import GOLD, INK, IVORY, PAPER, circle, group, line, path, rect

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"visual-assets/phase2"
FORMS = [
    ("world-tree","A broad tree with visible roots under an open sky","M128 208V90m0 45Q79 110 67 72m61 75q49-24 64-66m-64 110-54 18m54-18 50 17M67 123Q33 115 51 84Q39 55 74 47Q99 23 126 48Q158 24 179 49Q211 47 211 75Q230 100 199 116"),
    ("mountain-gateway","Three angular summits and a gate near the foot of the mountain","M24 173l68-99 31 44 31-63 76 118M65 112l27 10 22-18m17-4 23 11 22-16M103 182h54m-49 14v-25m44 25v-25"),
    ("celestial-orbit","A bright sun surrounded by the paths of three celestial bodies","M33 128c0-38 191-38 191 0s-191 38-191 0m96-97c38 0 38 193 0 193s-38-193 0-193M77 77c25-25 127 77 103 103s-128-76-103-103"),
    ("ritual-calendar","A circular festival calendar with a central axial mark and four season points","M128 38v24m0 132v24M38 128h24m132 0h24M64 64l17 17m94 94 17 17M64 192l17-17m94-94 17-17M128 98v30l28 22"),
    ("lotus-cosmogram","Eight petals around a square and a quiet central opening","M128 126Q82 87 128 45Q174 87 128 126Zm0 4q46 39 0 81-46-42 0-81Zm-2-2q-39 46-81 0 42-46 81 0Zm4 0q39-46 81 0-42 46-81 0Z"),
    ("star-vault","Three hand-drawn stars above an open architectural vault","M40 204V145Q40 67 128 50Q216 67 216 145V204m-139 0v-59q0-49 51-65 51 16 51 65v59M128 94v14m-7-7h14m-26 27h10m-5-5v10m19 15h15m-7-7v14"),
    ("river-procession","A route follows a broad river past a sequence of stone markers","M31 200C76 200 185 217 181 163S49 157 63 108s93 0 107-57M28 181c51 0 152 18 143-24S46 153 53 106s86-6 101-55"),
    ("feathered-serpent","Imagined feathered serpent with a coiling body","M64 89q13-24 37-22l13-14 3 19 18-7-4 19q8 20-12 28-10 6-24 1-27-9-33 10-13 32 48 36t63 20q0 26-61 24-37-1-42-10m63-68q48 0 58 26m-75-18q19-7 32 4m-22-20 23-10"),
    ("moon-hare","A hare in profile before a crescent moon","M83 183q-8-16 0-33l17-24q-8-7-7-15 3-10 13-9l-8-39q0-14 8-11l19 43 2-38q3-11 13-7l2 53q17 10 12 23-3 10-20 14l21 24q28 4 25 15l-42 3-22-14-12 14Z"),
    ("mythic-bird","Imagined crested bird with raised wings and a spread tail","M128 140Q105 76 45 63q12 60 58 91Q78 179 61 199q46-1 67-45 21 44 67 45-17-20-42-45 46-31 58-91-60 13-83 77Zm0-43q-10-19 1-28l8-5-3 15 15 5-12 4"),
    ("underworld-ferry","A narrow boat and pole below the arch of a dark passage","M45 164h166q-26 25-42 25H91q-26-5-46-25m66-3v-34l9-15 10 18v31m16 0 45-63M40 141q0-68 88-87 88 19 88 87"),
    ("thunder-drum","A round drum with laced sides and two crossed beaters","M66 107q62-40 124 0v52q-62 40-124 0Zm0 1q62 35 124 0m-113 7 12 52 18-43 21 49 19-49 19 43 14-50m-78-47 57-31m-7 58-42-57"),
    ("manuscript-leaf","A manuscript leaf with ruled writing and a small floral headpiece","M69 53h118v151H69Zm26 53h68m-68 17h68m-68 17h68m-68 17h68m-68 17h50M128 89q-29-12-26-25 19 0 26 25 7-25 26-25 3 13-26 25"),
    ("ritual-mantle","A fictional ceremonial mantle displayed with a clasp and a woven border","M124 53 80 67l-44 59 34 22 17-20-1 69h85l-1-69 17 20 33-22-42-59-47-14-3 20Zm-36 128h81M92 75q8 31 36 42 28-11 36-42"),
    ("grove-and-spring","Three reeds and a spring issuing from a rocky cleft","M33 192q49-23 96-12l39-5 55 13M133 174q-11-18 9-27t14-27m-21-76-20 93-28-39-29 63m102-105 34 98M54 76v55m-12-24 12 12 10-20M198 74v58m-9-31 9 10 11-21"),
    ("sacred-lamp","Imagined oil lamp with a suspended flame","M46 137q40-11 63 2 28 16 63 9 21-4 38-24l-10 39q-37 33-100 28-50-3-54-54Zm91 56v16m-34 0h69m20-82q-16-16 1-38 14-13 10-28 23 30-11 66"),
    ("plant-study","A sprig with paired leaves, buds and a low root drawing","M127 199q7-101 14-145m-7 91q-43-11-55-39 32-1 55 39Zm3-23q10-38 43-41-5 31-43 41Zm-8 39q-43-7-55-28 32-7 55 28Zm11-65q-37-16-39-40 28 6 39 40Zm-13 103-24 16m24-16 22 1"),
    ("esoteric-diagram","Interlaced triangles and orbits in an original diagram","M128 55 195 171H61ZM128 201 61 85h134ZM128 57v142M63 85l130 86M193 85 63 171"),
]


def create():
    OUT.mkdir(parents=True,exist_ok=True)
    records=[]
    for number,(slug,alt,drawing) in enumerate(FORMS):
        title=slug.replace("-"," ").title()
        art=rect(0,0,320,320,IVORY)+rect(17,17,286,286,"none",GOLD)+rect(22,22,276,276,"none",PAPER)
        art+=circle(160,160,119,"none",GOLD,.8)+circle(160,160,108,PAPER,GOLD,.65)
        for x,y in [(31,31),(289,31),(31,289),(289,289)]:
            art+=circle(x,y,3,GOLD)
        if number in {2,3,4,8,17}:
            art+=circle(160,160,65,"none",GOLD,.65)+circle(160,160,41,"none",GOLD,.7)
        art+=group(path(drawing,INK,"none",2.5),"translate(32 32)")
        art+=line(102,270,218,270,GOLD,.7)
        doc=(f'<svg xmlns="http://www.w3.org/2000/svg" width="320" height="320" viewBox="0 0 320 320" '
             f'role="img" aria-labelledby="n d"><title id="n">{html.escape(title)}</title>'
             f'<desc id="d">{html.escape(alt)}</desc>{art}</svg>\n')
        p=OUT/(slug+".svg")
        p.write_text(doc)
        records.append(dict(id="phase2/"+slug,path=str(p.relative_to(ROOT)),title=title,alt=alt,width=320,height=320,
                            use="Decorative editorial illustration; culturally specific items require separate interpretive labels.",
                            licence="visual-assets/LICENSE.md",provenance="Original GOD vector art created for Phase II",
                            sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    (OUT/"manifest.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n")
    return len(records)


if __name__=="__main__":
    print(create())
