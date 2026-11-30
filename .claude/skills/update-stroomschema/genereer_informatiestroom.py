"""Genereer het stroomschema (informatiestroom) als SVG in Npuls-huisstijl.

Gebruik, vanuit de root van de repo:
    python .claude/skills/update-stroomschema/genereer_informatiestroom.py assets/informatiestroom.svg

Pas alleen het blok GEGEVENS aan. De opmaak eronder volgt vanzelf. Kleuren, vakken en lijnen
komen uit npuls_svg.py, een kopie uit de skill stroomschema in cedanl/.github.
"""

import sys

from npuls_svg import (
    BLAUW,
    GEEL,
    GRIJS,
    GROEN,
    LICHT_GROEN,
    LICHT_ORANJE,
    LICHT_ROZE,
    ORANJE,
    ROZE,
    Tekening,
    check_kleur,
    maak_voet,
)

# ---------------------------------------------------------------------------
# GEGEVENS
# ---------------------------------------------------------------------------
TITEL = "Van DUO-bestand naar inzicht"
ONDERTITEL = "Mbo en hbo/wo stellen dezelfde vragen. Lees van onder naar boven."
STAND = "november 2026"

# Per sector twee producten: links studiesucces, rechts bekostiging.
# "bestanden": maximaal vier, van links naar rechts.
#   naar      = {productindex: "vast" | "optioneel"}  -> lijn naar dat product
#   stippel   = stippelrand (bestand is optioneel)
#   ontbreekt = geel vak zonder lijnen (bestand bestaat niet)
#   periode   = welke periode het bestand beslaat (blauwe regel onderin)
# "alternatief": stippellijn van tool van product A naar product B.
SECTOREN = [
    {
        "label": "Hbo en wo",
        "producten": [
            {"titel": ["Staat van de", "Onderwijsinstelling"], "uitleg": "instroom, rendement, uitval, wissel",
             "tool": ["Inschrijvingshistorie", "decoderen, controleren; 1 levering"]},
            {"titel": ["Bekostigingsdashboard"], "uitleg": "aantallen en redenen",
             "tool": ["Bekostiging per inschrijving", "decoderen, controleren, samenvoegen"]},
        ],
        "bestanden": [
            {"naam": "1cijferHO", "uitleg": "studentenbestand", "periode": "hele historie", "naar": {0: "vast"}},
            {"naam": "VAKHAVW", "uitleg": "havo/vwo-cijfers", "periode": "meerdere jaren", "naar": {0: "optioneel"}, "stippel": True},
            {"naam": "VLPBEK", "uitleg": "DEFBEK", "uitleg_vet": True, "periode": "1 jaar", "naar": {1: "vast"}},
            {"naam": "HISBEK", "uitleg": "bekostiging", "periode": "eerdere jaren", "naar": {1: "optioneel"}, "stippel": True},
        ],
        "alternatief": None,
    },
    {
        "label": "Mbo",
        "producten": [
            {"titel": ["Staat van de", "Onderwijsinstelling MBO"], "uitleg": "indicatoren studiesucces mbo",
             "tool": ["Inschrijvingshistorie", "decoderen, controleren; RO's stapelen"]},
            {"titel": ["Bekostigingsdashboard"], "uitleg": "aantallen",
             "tool": ["Bekostiging per inschrijving", "decoderen, controleren, samenvoegen"]},
        ],
        "bestanden": [
            {"naam": "Geen", "uitleg": "studentenbestand", "ontbreekt": True},
            {"naam": "RO", "uitleg": "registratieoverzicht", "periode": "max. 2 jaar", "naar": {0: "vast", 1: "vast"}},
            {"naam": "TBG-i", "uitleg": "bekostiging", "periode": "1 jaar", "naar": {0: "optioneel", 1: "vast"}},
            {"naam": "Afslag", "uitleg": "registerlevering IP", "periode": "1 oktober", "naar": {1: "vast"}},
        ],
        # mbo-bekostiging-bestanden kan het datamodel aan Staat MBO leveren
        "alternatief": (1, 0),
    },
]

LEGENDA = ["Product", "Bruikbaar maken", "Bestand van DUO", "Ontbreekt in het mbo"]
LEGENDA_LIJN = "Optioneel of alternatieve route"
GROND_LABEL = "BESTANDEN VAN DUO"

# ---------------------------------------------------------------------------
# OPMAAK
# ---------------------------------------------------------------------------
W, H = 1200, 840
SECTOR_CX = (310, 894)
KOLOM_DX = 140                      # afstand productkolom tot midden van de boom
STAM_DX = 12                        # halve afstand tussen de twee stammen
WORTEL_X0 = (40, 624)               # linkerrand van de eerste wortel per sector
LEAF_Y, LEAF_H, LEAF_W = 180, 90, 260
TOOL_Y, TOOL_H, TOOL_W = 328, 62, 250
TRUNK_TOP, TRUNK_BOT = 452, 548
ROOT_Y, ROOT_H, ROOT_W, ROOT_GAP = 606, 74, 128, 8


def teken_stam(t: Tekening, tool_x: float, stam_x: float, wortels: list[tuple]) -> None:
    """Lijn van tool omlaag via de stam naar elke wortel; wortels = [(x, gestippeld)]."""
    y0 = TOOL_Y + TOOL_H
    t.path(
        f"M{tool_x},{y0} C{tool_x},{y0 + 50} {stam_x},{TRUNK_TOP - 40} {stam_x},{TRUNK_TOP} "
        f"L{stam_x},{TRUNK_BOT}"
    )
    for rx, dashed in wortels:
        t.path(
            f"M{stam_x},{TRUNK_BOT} C{stam_x},{TRUNK_BOT + 36} {rx},{ROOT_Y - 36} {rx},{ROOT_Y}",
            dashed=dashed,
        )


def teken_sector(t: Tekening, sector: dict, cx: float, x0: float) -> None:
    """Eén boom: sectorlabel, kruin met producten, stam met tools en wortels met bestanden."""
    kolommen = (cx - KOLOM_DX, cx + KOLOM_DX)
    stammen = (cx - STAM_DX, cx + STAM_DX)
    wortel_x = [x0 + ROOT_W / 2 + i * (ROOT_W + ROOT_GAP) for i in range(len(sector["bestanden"]))]

    # Sectorlabel, kruin en stam als achtergrond
    check_kleur(BLAUW, GEEL)
    t.out.append(f'<rect x="{cx - 90}" y="118" width="180" height="32" rx="16" fill="{BLAUW}"/>')
    t.text(cx, 139, sector["label"], size=15, weight=600, fill=GEEL)
    t.out.append(
        f'<rect x="{cx - 287}" y="{LEAF_Y - 14}" width="574" height="{LEAF_H + 28}" rx="58" '
        f'fill="{LICHT_GROEN}"/>'
    )
    t.out.append(
        f'<rect x="{cx - 40}" y="{TRUNK_TOP - 34}" width="80" '
        f'height="{TRUNK_BOT - TRUNK_TOP + 48}" rx="22" fill="{LICHT_ORANJE}"/>'
    )

    # Lijnen eerst, zodat de vakken erover liggen
    for p in range(len(sector["producten"])):
        wortels = [
            (wortel_x[i], b["naar"][p] == "optioneel")
            for i, b in enumerate(sector["bestanden"])
            if p in b.get("naar", {})
        ]
        teken_stam(t, kolommen[p], stammen[p], wortels)
        t.path(f"M{kolommen[p]},{LEAF_Y + LEAF_H} L{kolommen[p]},{TOOL_Y}")
    if sector["alternatief"]:
        van, naar = (kolommen[i] for i in sector["alternatief"])
        richting = 1 if van > naar else -1
        t.path(
            f"M{van - richting * 60},{TOOL_Y} C{van - richting * 90},{TOOL_Y - 40} "
            f"{naar + richting * 80},{LEAF_Y + LEAF_H + 30} {naar + richting * 70},{LEAF_Y + LEAF_H}",
            dashed=True,
            width=1.8,
        )

    for p, prod in enumerate(sector["producten"]):
        regels = [(titel, True) for titel in prod["titel"]] + [(prod["uitleg"], False)]
        t.box(kolommen[p], LEAF_Y, LEAF_W, LEAF_H, GROEN, regels, rx=45)
        t.box(
            kolommen[p], TOOL_Y, TOOL_W, TOOL_H, ORANJE,
            [(prod["tool"][0], True), (prod["tool"][1], False)],
        )

    for x, b in zip(wortel_x, sector["bestanden"], strict=False):
        fill = GEEL if b.get("ontbreekt") else ROZE
        klein = len(b["uitleg"]) > 17
        regels = [(b["naam"], True), (b["uitleg"], b.get("uitleg_vet", False))]
        if b.get("periode"):
            regels.append((b["periode"], False, BLAUW))
        t.box(
            x, ROOT_Y, ROOT_W, ROOT_H, fill, regels,
            dashed=b.get("stippel") or b.get("ontbreekt"),
            sizes=(14, 11.5 if klein else 12.5),
        )


def beschrijving() -> str:
    """Tekstalternatief voor schermlezers, afgeleid uit GEGEVENS."""
    delen = []
    for s in SECTOREN:
        for p, prod in enumerate(s["producten"]):
            bronnen = [b["naam"] for b in s["bestanden"] if p in b.get("naar", {})]
            delen.append(
                f'{s["label"]}: {", ".join(bronnen)} via {prod["tool"][0].lower()} '
                f'({prod["tool"][1]}) naar {" ".join(prod["titel"])}.'
            )
    return " ".join(delen)


t = Tekening(W, H)
t.achtergrond()
t.kop(TITEL, ONDERTITEL)

# Grond onder beide bomen
t.out.append(
    f'<rect x="30" y="{TRUNK_BOT + 14}" width="{W - 60}" '
    f'height="{ROOT_Y + ROOT_H + 44 - TRUNK_BOT - 14}" rx="14" fill="{LICHT_ROZE}"/>'
)
check_kleur(LICHT_ROZE, GRIJS)
t.text(W / 2, ROOT_Y + ROOT_H + 26, GROND_LABEL, size=11.5, weight=600, fill=GRIJS)

for sector, cx, x0 in zip(SECTOREN, SECTOR_CX, WORTEL_X0, strict=False):
    teken_sector(t, sector, cx, x0)

ly = 770
kleuren = [(GROEN, False), (ORANJE, False), (ROZE, False), (GEEL, True)]
x = t.legenda(40, ly, [(f, label, d) for (f, d), label in zip(kleuren, LEGENDA, strict=True)])
t.path(f"M{x},{ly - 4} L{x + 40},{ly - 4}", dashed=True, width=2)
t.text(x + 50, ly + 1, LEGENDA_LIJN, size=13.5, anchor="start")

t.voet(816, maak_voet(STAND))
t.schrijf(sys.argv[1], TITEL, beschrijving())
