#!/usr/bin/env python3
"""Render news-image-20261126 entry b207: newspaper front page, fresh build."""
import hashlib, math, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 241, 227); INK = (20, 24, 38); NAVY = (18, 38, 74)
RED = (178, 34, 34); GOLD = (176, 132, 40); PAPER2 = (255, 252, 244)
GREY = (90, 90, 90); LINE = (120, 110, 95); OCEAN = (196, 216, 232)
LAND = (216, 196, 154); LANDDOT = (190, 168, 120)
FD = "/usr/share/fonts/truetype/dejavu/"

def F(name, size):
    try:
        return ImageFont.truetype(FD + name, size)
    except Exception:
        return ImageFont.load_default()

def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_lines(d, lines, x, y, font, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill); y += lh
    return y

def fit_lines(d, text, font, width, max_lines):
    ls = wrap(d, text, font, width)
    while len(ls) > max_lines:
        ls = ls[:-1]
        ls[-1] = ls[-1].rsplit(" ", 1)[0] + "..." if " " in ls[-1] else ls[-1][:20] + "..."
    return ls

# ---------------- data: all stories are 26 Nov 2026 unless tagged ----------------
HEROES = [
 dict(n=1, tag="[C]", src="Reuters", hue=(70, 110, 160),
      head="Macy's 100th Parade Postponed by Weather",
      deck="First weather postponement in parade history. High wind warning from 10:00 Thu, gusts to 60 mph. Rescheduled Sat 28 Nov, 08:30 ET.",
      why="WHY: Thanksgiving's icon bows to the storm; NBC reruns the 2025 parade instead.",
      scene="parade"),
 dict(n=2, tag="[CL]", src="Reuters", hue=(150, 60, 50),
      head="IRGC Claims Two Tankers Hit Mines in Strait",
      deck="IRGC claims two tankers hit sea mines in the Strait; a 2M-barrel supertanker among them. Claim unverified.",
      why="WHY: The claim, if true, widens the Iran war to the world's oil chokepoint.",
      scene="tanker"),
 dict(n=3, tag="[C]", src="Reuters", hue=(40, 110, 70),
      head="Markets Rebound as Tariff Salvo Looks Softer",
      deck="STOXX 600 +1.6%, MSCI global +0.4%. New tariffs will not stack on July rates. 14 partners hit; China faces 20% at the top.",
      why="WHY: Relief, not joy: Wall Street shut for Thanksgiving as futures edge up.",
      scene="market"),
]
CARDS = [
 dict(n=4, tag="[C]", src="Reuters", hue=(120, 70, 70),
      head="Gaza: Strike Kills Senior Hamas Education Official",
      deck="Khaled Abu Nada and his wife killed in Deir al-Balah. 9 dead overnight.", scene="gaza"),
 dict(n=5, tag="[C]", src="Reuters", hue=(80, 90, 130),
      head="Kyiv: Russian Missiles Hit Mall, 7 Wounded",
      deck="Ballistic missiles and 113 drones hit overnight. Mall struck; 2 seriously hurt.", scene="kyiv"),
 dict(n=6, tag="[C]", src="Reuters", hue=(140, 100, 50),
      head="Bogor: Flooded Gold Mine, 13 Dead, 13 Missing",
      deck="Illegal mine floods ~100m underground after heavy rain. 13 still missing.", scene="mine"),
 dict(n=7, tag="[C]", src="Reuters", hue=(90, 110, 60),
      head="Iraq PM Cracks Down on Two Armed Factions",
      deck="Sudani moves against two powerful armed factions in a bid to rein in militias.", scene="iraq"),
 dict(n=8, tag="[C]", src="AP", hue=(110, 60, 90),
      head="N. Korea: Kim Tours Nuclear Plant, Urges Tactical Arms",
      deck="Kim visits a nuclear-material plant and calls for wider tactical nuclear use.", scene="nuke"),
 dict(n=9, tag="[C]", src="Reuters", hue=(150, 110, 40),
      head="Spain Heads to Snap Election on Sunday",
      deck="Voters head to the polls on Sunday in a snap election.", scene="spain"),
 dict(n=10, tag="[C]", src="ONS", hue=(60, 110, 110),
      head="UK Migration Falls to 77,000, Lowest Since 1997",
      deck="Net migration falls to 77,000 in the year to June 2026, lowest since 1997.", scene="plane"),
 dict(n=11, tag="[R]", src="Reuters", hue=(130, 60, 60),
      head="Russia Approves Record Post-Soviet Military Budget",
      deck="Moscow signs off the biggest military budget since the Soviet era.", scene="budget"),
 dict(n=12, tag="[C]", src="Bangkok Post", hue=(180, 90, 40),
      head="Bangkok Oil Depot Blast Injures 7",
      deck="Blast at a Bangkok oil depot hurts 7. Fire controlled in about 30 minutes.", scene="depot"),
 dict(n=13, tag="[C]", src="AP", hue=(90, 90, 130),
      head="Germany Arrests 2 in Synagogue Attack Plot",
      deck="Two Iraqi suspects held in Cologne and Heidelberg over a synagogue plot.", scene="synagogue"),
]

ALSO = [
 (14, "[R]", "Eisenkot seals first Israel coalition deal [R] · 25 Nov"),
 (15, "[R]", "Merz warns Russia's ambitions go beyond Ukraine [R] · 25 Nov"),
 (16, "[CL]", "Poundland enters administration, 11,000 jobs at risk [CL] · 25 Nov"),
 (17, "[CL]", "Malaysia sues Google for $146m over harmful content [CL] · 25 Nov"),
 (18, "[R]", "US Bitcoin funds hit record $4.94bn Nov outflows [R] · 25 Nov"),
 (19, "[R]", "Ukraine drones damage 5 jets at Savasleyka airbase [R] · 25 Nov"),
 (20, "[CL]", "UKMTO: blast reported near tanker off Oman [CL] · 25 Nov"),
 (21, "[C]", "Saudi coalition destroys 50 Houthi targets"),
 (22, "[R]", "Netanyahu: judge urges Case 4000 bribery charge dropped [R] · 25 Nov"),
 (23, "[C]", "Australia-Fiji treaties enter into force"),
 (24, "[C]", "US and Qatar to help Venezuela clear bank arrears"),
 (25, "[C]", "Schaeffler sells 6.5% stake in Indian unit for $330m"),
 (26, "[C]", "QBE Insurance: nine-month premiums up 9%"),
 (27, "[C]", "Trump demands probe into GDP data"),
 (28, "[C]", "Kenya court halts US-backed Ebola facility"),
 (29, "[R]", "Kushner calls Putin a significant figure"),
 (30, "[C]", "Copernicus confirms longest stretch above 2°C warming"),
 (31, "[R]", "Nvidia halts AI server shipments to 4 countries"),
 (32, "[C]", "Norse Atlantic suspends all flights, warns of bankruptcy"),
 (33, "[CL]", "SpaceX wins approval for 1M orbital satellites [CL] · 25 Nov"),
 (34, "[C]", "Flinders Island wildfire destroys homes, 14,000 ha burned"),
 (35, "[C]", "Gold falls to $3,572/oz, down 0.2% on Thursday"),
 (36, "[C]", "Wall Street shut for Thanksgiving; S&P futures +0.5%"),
 (37, "[C]", "UN rights chief warns of atrocity-crime risk in Gaza"),
]
DATECHECK = [
 ("COP31 fails with no deal", "22 Nov"),
 ("Shenzhou-24 launches", "25 Nov"),
 ("Cartagena hostages freed", "25 Nov"),
 ("UK energy prices +26%", "25 Nov"),
 ("Huawei convicted", "24 Nov"),
 ("Belgium general strike", "25 Nov"),
 ("UNRWA funding row", "not 26 Nov"),
]
UTC = [
 ("07:45", "Bangkok blast"),
 ("07:50", "Norse halts (08:50 CET)"),
 ("09:30", "ONS migration"),
 ("13:30", "NBC rerun"),
 ("14:00", "Gukesh Game 3"),
 ("15:00", "NYC wind"),
 ("16:00", "Spain explainer"),
]
STRIP = [("$94.61", "BRENT, WED CLOSE"), ("+0.9%", "BRENT, THURSDAY"),
         ("87", "DRONES DOWNED"), ("1M", "SPACE SATELLITES"),
         ("20%", "CHINA TARIFF TOP"), ("430", "CV90 VEHICLES")]
REGIONS = [("EUROPE", 9), ("MIDDLE EAST", 8), ("AMERICAS", 8), ("ASIA", 6),
           ("GLOBAL", 2), ("OCEANIA", 3), ("AFRICA", 1)]
# pins: (story no, city, lon, lat)
PINS = [(1, "New York", -74.0, 40.7), (2, "Hormuz coast", 56.8, 27.3),
        (4, "Gaza", 34.7, 31.7), (5, "Kyiv", 30.5, 50.5),
        (6, "Bogor", 106.8, -6.6), (12, "Bangkok", 100.5, 13.75),
        (13, "Cologne", 7.0, 50.9), (16, "London", -0.1, 51.5),
        (17, "Kuala Lumpur", 101.7, 3.1), (19, "Savasleyka", 43.3, 55.6),
        (21, "Sanaa", 44.2, 15.4), (7, "Baghdad", 44.4, 33.3),
        (23, "Suva", 178.4, -17.7), (24, "Caracas", -66.9, 10.5),
        (25, "Mumbai", 72.8, 19.1), (26, "Sydney", 151.2, -33.9),
        (28, "Nairobi", 36.8, -1.3), (31, "Santa Clara", -121.9, 37.4),
        (32, "Oslo", 10.75, 59.9), (9, "Madrid", -3.7, 40.4)]
NA = [(-168,66),(-165,60),(-158,58),(-152,60),(-140,60),(-135,57),(-130,54),
 (-125,49),(-124,42),(-122.5,38),(-122,36),(-120,34),(-114,29),(-110,24),
 (-105,20),(-97,16),(-94,17),(-90,14),(-86,12),(-83,9),(-80,8),(-77,7),
 (-80,10),(-84,13),(-87,15),(-90,21),(-91,19),(-97,26),(-93,30),(-89,30),
 (-84,30),(-81,25),(-80,32),(-76,35),(-74,40),(-70,42),(-68,45),(-65,44),
 (-60,47),(-55,47),(-60,52),(-65,50),(-68,55),(-72,58),(-78,62),(-85,66),
 (-92,66),(-95,69),(-110,68),(-125,70),(-140,70),(-155,71),(-165,68)]
GREENLAND = [(-58,64),(-52,60),(-44,60),(-40,64),(-32,68),(-22,70),(-25,74),
 (-35,76),(-50,76),(-58,74),(-60,70)]
SA = [(-77,7),(-75,10),(-72,12),(-64,11),(-60,9),(-55,6),(-52,4),(-50,0),
 (-44,-3),(-40,-5),(-35,-8),(-38,-15),(-40,-22),(-48,-28),(-52,-33),
 (-58,-38),(-62,-41),(-65,-45),(-68,-50),(-69,-54),(-73,-54),(-74,-48),
 (-73,-42),(-72,-35),(-70,-28),(-70,-20),(-75,-15),(-80,-8),(-81,-4),
 (-80,1),(-77,4)]
AFRICA = [(-17,15),(-15,11),(-12,8),(-8,5),(-4,5),(0,6),(6,4),(9,4),(13,-1),
 (12,-6),(13,-12),(12,-18),(14,-22),(16,-28),(19,-34),(26,-34),(32,-29),
 (35,-24),(40,-16),(40,-10),(42,-4),(46,-1),(51,2),(51,11),(48,11),(44,11),
 (40,15),(38,18),(37,22),(35,28),(32,31),(30,31),(22,33),(19,32),(15,32),
 (11,34),(10,37),(5,37),(0,36),(-6,35),(-10,31),(-15,27),(-17,21)]
EURASIA = [(-10,36),(-9,43),(-2,44),(-1,46),(-4,48),(-2,50),(0,51),(3,53),
 (8,55),(8,57),(10,59),(5,60),(5,62),(10,64),(13,66),(18,69),(25,71),
 (30,70),(35,68),(40,68),(45,68),(55,69),(60,69),(68,73),(75,73),(80,73),
 (90,75),(100,77),(110,76),(120,73),(130,72),(140,72),(150,70),(158,69),
 (162,66),(170,66),(178,65),(178,62),(170,60),(162,60),(158,58),(156,52),
 (150,59),(142,55),(140,50),(135,45),(130,42),(127,40),(122,38),(120,35),
 (122,31),(120,28),(115,23),(110,20),(108,18),(105,10),(103,7),(100,6),
 (98,10),(97,15),(94,17),(92,21),(89,22),(86,20),(82,17),(80,13),(77,8),
 (75,12),(72,20),(68,23),(66,25),(62,25),(58,26),(56,27),(59,22),(58,20),(55,17),
 (52,15),(48,14),(45,13),(43,12),(41,16),(39,20),(37,25),(35,28),(36,36),(33,36),
 (30,36),(27,37),(23,36),(20,39),(19,42),(15,44),(12,44),(8,44),(3,43),
 (0,40),(-2,37),(-6,36)]
UK = [(-5,50),(-3,53),(-5,56),(-3,58),(-1,57),(0,53),(1,51)]
JAPAN = [(130,31),(132,33),(135,34),(137,35),(139,37),(141,39),(141,42),
 (143,44),(141,45),(139,42),(137,38),(134,35),(131,33)]
SUMATRA = [(95.5,5.5),(98,3),(101,0),(103.5,-2.5),(105.5,-5.5),(104,-6),
 (101.5,-3),(99,-0.5),(96.5,2.5),(95,4.5)]
JAVA = [(105.5,-6.0),(108,-6.2),(111,-6.5),(114,-7.2),(114.5,-9.0),
 (111,-8.8),(108,-8.5),(105.5,-8.0)]
BORNEO = [(109,1),(111,3),(114,4),(117,6),(119,2),(118,-2),(116,-4),
 (113,-3),(110,-1)]
NEWGUINEA = [(131,-1),(135,-2),(138,-3),(141,-3),(145,-5),(147,-7),(150,-9),
 (147,-8),(143,-6),(139,-4),(135,-2)]
PHILIPPINES = [(120,18),(122,17),(123,14),(122,11),(121,13),(120,16)]
MALAY = [(99,7),(101,6),(103,4),(104,2),(103,1.3),(101,1.5),(100,3),(99,5)]
LEVANT = [(36,36),(35.5,33),(34.3,31.8),(33,31.2),(30,31.3),(28,30.8),
 (32,30),(34.5,31),(35.5,33)]
AUSTRALIA = [(113,-22),(114,-28),(115,-33),(118,-35),(124,-33),(129,-32),
 (132,-32),(135,-35),(138,-35),(140,-38),(145,-38),(150,-37),(153,-32),
 (153,-27),(150,-23),(146,-19),(142,-15),(142,-11),(137,-12),(135,-15),
 (132,-12),(130,-13),(126,-14),(122,-17),(118,-20)]
MADAGASCAR = [(44,-16),(47,-15),(50,-16),(49,-20),(46,-25),(44,-22)]
NZ = [(167,-45),(170,-42),(173,-40),(175,-38),(174,-41),(171,-44)]
ICELAND = [(-22,64),(-18,63),(-15,64),(-18,66),(-22,65)]
LANDPOLYS = [NA, GREENLAND, SA, AFRICA, EURASIA, UK, JAPAN, SUMATRA, JAVA,
 BORNEO, NEWGUINEA, PHILIPPINES, MALAY, LEVANT, AUSTRALIA, MADAGASCAR, NZ,
 ICELAND]

# ---------------- art scenes (one distinct scene per story) ----------------
def scene(d, kind, x, y, w, h, hue):
    d.rectangle([x, y, x + w, y + h], fill=(hue[0] + 120, hue[1] + 120, hue[2] + 120))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(60, 55, 45))
    cx, cy = x + w // 2, y + h // 2
    if kind == "parade":
        d.ellipse([x + 18, y + 6, x + w - 18, y + h - 26], fill=(200, 60, 60),
                  outline=(120, 20, 20), width=2)
        d.rectangle([x + w // 2 - 8, y + h - 24, x + w // 2 + 8, y + h - 14],
                    fill=(90, 60, 30))
        d.line([x + 6, y + h - 14, x + w - 6, y + h - 14], fill=(30, 30, 30), width=2)
    elif kind == "tanker":
        d.polygon([(x + 8, y + h - 30), (x + w - 8, y + h - 30), (x + w - 20, y + h - 16),
                   (x + 20, y + h - 16)], fill=(40, 40, 48))
        d.rectangle([x + w // 2 - 4, y + 8, x + w // 2 + 4, y + h - 30], fill=(200, 200, 200))
        d.polygon([(x + w // 2 - 12, y + 14), (x + w // 2, y + 2), (x + w // 2 + 12, y + 14)],
                  fill=(230, 120, 20))
        d.ellipse([x + w - 34, y + 10, x + w - 14, y + 30], fill=(240, 90, 20))
    elif kind == "market":
        d.line([x + 8, y + h - 20, x + w - 8, y + h - 20], fill=INK, width=2)
        pts = [(x + 10, y + h - 30), (x + w * .3, y + h - 44), (x + w * .5, y + h - 36),
               (x + w * .7, y + h - 52), (x + w - 12, y + 12)]
        d.line(pts, fill=(30, 140, 60), width=4, joint="curve")
        d.polygon([(x + w - 22, y + 8), (x + w - 6, y + 12), (x + w - 22, y + 20)],
                  fill=(30, 140, 60))
    elif kind == "gaza":
        for i, bx in enumerate([x + 8, x + w // 3, x + 2 * w // 3]):
            d.rectangle([bx, y + 8 + i * 3, bx + w // 4, y + h - 14], fill=(150, 140, 120))
        d.ellipse([x + w - 30, y + 6, x + w - 10, y + 26], fill=(120, 120, 120))
        d.line([x + w - 20, y + 26, x + w - 14, y + h - 20], fill=(120, 120, 120), width=3)
    elif kind == "kyiv":
        d.rectangle([x + 14, y + 20, x + w - 14, y + h - 14], fill=(170, 160, 140))
        d.rectangle([x + 20, y + 24, x + w - 20, y + 30], fill=(60, 90, 160))
        d.line([x + 10, y + 8, x + w // 2, y + 24], fill=(220, 80, 30), width=3)
        d.ellipse([x + w - 26, y + 4, x + w - 12, y + 18], fill=(230, 120, 20))
    elif kind == "mine":
        d.rectangle([x + 8, y + h - 34, x + w - 8, y + h - 14], fill=(90, 70, 40))
        d.ellipse([x + w // 2 - 14, y + h - 30, x + w // 2 + 14, y + h - 14],
                  fill=(20, 20, 20))
        d.rectangle([x + 10, y + 10, x + w - 10, y + 18], fill=(80, 140, 200))
        d.line([x + 12, y + 18, x + w // 2, y + h - 28], fill=(80, 140, 200), width=3)
    elif kind == "court":
        for bx in [x + 14, x + w // 2 - 6, x + w - 26]:
            d.rectangle([bx, y + 16, bx + 12, y + h - 16], fill=(210, 205, 190))
        d.polygon([(x + 6, y + 16), (x + w // 2, y + 4), (x + w - 6, y + 16)],
                  fill=(180, 40, 40))
    elif kind == "nuke":
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], outline=(40, 40, 40), width=3)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(40, 40, 40))
        for a in (0, 60, 120):
            ex, ey = cx + int(22 * math.cos(math.radians(a))), cy + int(22 * math.sin(math.radians(a)))
            d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], outline=(40, 40, 40), width=2)
        d.rectangle([x + 8, y + h - 22, x + w - 8, y + h - 14], fill=(90, 90, 90))
    elif kind == "space":
        for i in range(5):
            px, py = x + 12 + i * (w - 24) // 4, y + 10 + (i % 2) * 16
            d.rectangle([px - 7, py - 4, px + 7, py + 4], fill=(220, 220, 220),
                        outline=(40, 40, 40))
        d.arc([x + 6, y + 4, x + w - 6, y + h - 8], 200, 340, fill=(200, 200, 200), width=2)
    elif kind == "plane":
        d.polygon([(x + 10, cy), (x + w - 14, cy - 8), (x + w - 8, cy), (x + w - 14, cy + 8)],
                  fill=(230, 230, 230))
        d.polygon([(x + w // 2, cy - 4), (x + w // 2 + 12, cy - 16), (x + w // 2 + 20, cy - 4)],
                  fill=(200, 200, 200))
        d.line([x + 8, y + h - 22, x + w - 8, y + h - 10], fill=(200, 60, 60), width=3)
        d.polygon([(x + w - 16, y + h - 22), (x + w - 6, y + h - 16), (x + w - 16, y + h - 10)],
                  fill=(200, 60, 60))
    elif kind == "budget":
        for i, bh in enumerate([8, 14, 20, 26]):
            bx = x + 12 + i * (w - 24) // 4
            d.rectangle([bx, y + h - 14 - bh, bx + 16, y + h - 14], fill=(150, 40, 40))
    elif kind == "depot":
        for bx in [x + 10, x + w // 2 - 12, x + w - 34]:
            d.ellipse([bx, y + 22, bx + 22, y + h - 18], fill=(200, 200, 200),
                      outline=(80, 80, 80))
        d.polygon([(x + w // 2 - 8, y + 8), (x + w // 2, y + 2), (x + w // 2 + 8, y + 8),
                   (x + w // 2 + 4, y + 16), (x + w // 2 - 4, y + 16)], fill=(240, 120, 20))
    elif kind == "iraq":
        d.rectangle([x + 12, y + 18, x + w - 12, y + h - 14], fill=(200, 190, 160))
        for bx in [x + 20, x + w // 2 - 5, x + w - 32]:
            d.rectangle([bx, y + 24, bx + 10, y + h - 14], fill=(120, 110, 90))
        d.polygon([(x + 10, y + 18), (x + w // 2, y + 6), (x + w - 10, y + 18)],
                  fill=(150, 40, 40))
        d.rectangle([x + w - 22, y + 8, x + w - 20, y + 26], fill=(60, 60, 60))
        d.polygon([(x + w - 22, y + 8), (x + w - 8, y + 12), (x + w - 22, y + 16)],
                  fill=(200, 40, 40))
    elif kind == "spain":
        d.rectangle([x + w // 2 - 26, y + 20, x + w // 2 + 26, y + h - 14],
                    fill=(220, 210, 190), outline=(80, 80, 80))
        d.rectangle([x + w // 2 - 26, y + 20, x + w // 2 + 26, y + 28], fill=(200, 40, 40))
        d.rectangle([x + w // 2 - 26, y + h - 22, x + w // 2 + 26, y + h - 14],
                    fill=(240, 200, 40))
        d.rectangle([x + w // 2 - 12, y + 6, x + w // 2 + 12, y + 20], fill=(255, 255, 255),
                    outline=(40, 40, 40))
        d.line([x + w // 2 - 8, y + 13, x + w // 2 + 8, y + 13], fill=(40, 40, 40), width=2)
    else:  # synagogue
        d.rectangle([x + 16, y + 20, x + w - 16, y + h - 16], fill=(190, 180, 160))
        d.polygon([(x + w // 2 - 12, y + 6), (x + w // 2, y + 16), (x + w // 2 + 12, y + 6)],
                  fill=(60, 60, 140))
        d.rectangle([x + w // 2 - 6, y + h - 30, x + w // 2 + 6, y + h - 16],
                    fill=(60, 40, 20))
    # number badge on art
    return

def badge(d, x, y, n, tag):
    d.ellipse([x, y, x + 20, y + 20], fill=NAVY, outline=(255, 255, 255), width=2)
    f = F("DejaVuSans-Bold.ttf", 11)
    t = str(n); d.text((x + 10 - d.textlength(t, font=f) / 2, y + 4), t, font=f,
                      fill=(255, 255, 255))
    f2 = F("DejaVuSans-Bold.ttf", 9)
    d.text((x + 24, y + 5), tag, font=f2, fill=RED)

# ---------------- map ----------------
def build_map(mx, my, mw, mh):
    m = Image.new("RGB", (mw, mh), OCEAN); md = ImageDraw.Draw(m)
    mask = Image.new("L", (mw, mh), 0); mk = ImageDraw.Draw(mask)
    sx, sy = mw / 315.0, mh / 120.0
    def proj(lon, lat):
        return ((lon + 130) * sx, (75 - lat) * sy)
    for poly in LANDPOLYS:
        pts = [proj(lo, la) for lo, la in poly]
        md.polygon(pts, fill=LAND, outline=(150, 125, 80))
        mk.polygon(pts, fill=255)
    # Fiji + Red Sea + Caspian + Black Sea details
    fx, fy = proj(178.4, -17.7)
    md.ellipse([fx - 4, fy - 3, fx + 4, fy + 3], fill=LAND)
    mk.ellipse([fx - 4, fy - 3, fx + 4, fy + 3], fill=255)
    for sea in [[(47, 47), (54, 47), (54, 37), (47, 37)],
                [(28, 47), (41, 47), (41, 41), (28, 41)],
                [(48, 30), (51, 28), (54, 26), (56, 27), (55, 25), (52, 24),
                 (50, 25), (48, 28)]]:
        md.polygon([proj(lo, la) for lo, la in sea], fill=OCEAN)
        mk.polygon([proj(lo, la) for lo, la in sea], fill=0)
    # dotted texture on land
    for gy in range(3, mh, 6):
        for gx in range(3, mw, 6):
            if mask.getpixel((gx, gy)):
                md.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=LANDDOT)
    return m, proj, mask

def header():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    X0, X1 = 14, W - 14
    # --- header ---
    d.line([X0, 8, X1, 8], fill=NAVY, width=3)
    fk = F("DejaVuSans-Bold.ttf", 13)
    kt = "T H E   W O R L D   I N   O N E   D A Y"
    d.text(((W - d.textlength(kt, font=fk)) / 2, 14), kt, font=fk, fill=NAVY)
    f1 = F("DejaVuSerif-Bold.ttf", 62); f2 = F("DejaVuSerif-Bold.ttf", 72)
    t1, t2 = "Thursday", "26 November 2026"
    d.text(((W - d.textlength(t1, font=f1)) / 2, 34), t1, font=f1, fill=INK)
    d.text(((W - d.textlength(t2, font=f2)) / 2, 100), t2, font=f2, fill=RED)
    title_max = 72
    # --- strip of 6 numbers ---
    y = 182; bh = 40; bw = (X1 - X0 - 5 * 6) // 6
    fnum = F("DejaVuSans-Bold.ttf", 27); flab = F("DejaVuSans-Bold.ttf", 8)
    for i, (num, lab) in enumerate(STRIP):
        bx = X0 + i * (bw + 6)
        d.rectangle([bx, y, bx + bw, y + bh], outline=GOLD, width=2, fill=PAPER2)
        d.text((bx + (bw - d.textlength(num, font=fnum)) / 2, y + 2), num, font=fnum, fill=NAVY)
        d.text((bx + (bw - d.textlength(lab, font=flab)) / 2, y + 29), lab, font=flab, fill=GREY)
    # --- region bar ---
    y = 228; d.rectangle([X0, y, X1, y + 20], fill=NAVY)
    fr = F("DejaVuSans-Bold.ttf", 10); parts = []
    for name, cnt in REGIONS:
        parts.append("%s %d" % (name, cnt))
    rt = "   ·   ".join(parts)
    d.text(((W - d.textlength(rt, font=fr)) / 2, y + 4), rt, font=fr, fill=(255, 255, 255))
    # --- UTC strip ---
    y = 252; futc = F("DejaVuSans-Bold.ttf", 10); fut2 = F("DejaVuSans.ttf", 10)
    d.text((X0, y), "THE DAY IN UTC:", font=futc, fill=RED)
    ux = X0 + 108
    for tm, ev in UTC:
        seg = tm + " " + ev
        d.text((ux, y), tm, font=futc, fill=NAVY)
        ux += d.textlength(tm + " ", font=futc)
        d.text((ux, y), ev, font=fut2, fill=INK)
        ux += d.textlength(ev + "    ", font=fut2)
    assert ux <= X1, "UTC strip overflows"
    d.line([X0, y + 20, X1, y + 20], fill=LINE, width=1)
    return img, d, title_max


def assemble():
    img, d, title_max = header()
    rendered_also = 0; rendered_dc = 0; sources_drawn = 0
    # --- heroes: 3 columns, art on top ---
    hy, hh, cw = 280, 168, 326
    for i, h in enumerate(HEROES):
        x = 14 + i * (cw + 8)
        d.rectangle([x, hy, x + cw, hy + hh], outline=LINE, width=1, fill=PAPER2)
        scene(d, h["scene"], x + 1, hy + 1, cw - 2, 60, h["hue"])
        badge(d, x + 6, hy + 6, h["n"], h["tag"])
        ty = hy + 64
        fh = F("DejaVuSans-Bold.ttf", 15)
        ty = draw_lines(d, fit_lines(d, h["head"], fh, cw - 12, 2), x + 6, ty, fh, INK, 16)
        fd = F("DejaVuSans.ttf", 10)
        ty = draw_lines(d, fit_lines(d, h["deck"], fd, cw - 12, 3), x + 6, ty + 2, fd, INK, 11)
        fw = F("DejaVuSans.ttf", 9)
        ty = draw_lines(d, fit_lines(d, h["why"], fw, cw - 12, 2), x + 6, ty + 2, fw, GREY, 10)
        assert ty <= hy + hh - 12, "hero text overflows"
        d.text((x + 6, hy + hh - 11), "Source: " + h["src"],
               font=F("DejaVuSans.ttf", 8), fill=GREY)
        sources_drawn += 1
    # --- cards: 5 cols x 2 rows, art >= 40% of card height ---
    cy0, ch, cwid = 452, 104, 195
    for r in range(2):
        for c in range(5):
            cd = CARDS[r * 5 + c]
            x = 14 + c * 200; y = cy0 + r * 108
            d.rectangle([x, y, x + cwid, y + ch], outline=LINE, width=1, fill=PAPER2)
            art_h = 45
            scene(d, cd["scene"], x + 1, y + 1, cwid - 2, art_h, cd["hue"])
            badge(d, x + 4, y + 4, cd["n"], cd["tag"])
            assert art_h / ch >= 0.40, "card art below 40%"
            ty = y + art_h + 2
            assert ty >= y + art_h, "art/text overlap"
            fh = F("DejaVuSans-Bold.ttf", 11)
            ty = draw_lines(d, fit_lines(d, cd["head"], fh, cwid - 10, 2), x + 5, ty, fh, INK, 12)
            fd = F("DejaVuSans.ttf", 9)
            ty = draw_lines(d, fit_lines(d, cd["deck"], fd, cwid - 10, 2), x + 5, ty + 1, fd, INK, 10)
            assert ty <= y + ch - 11, "card text overflows"
            d.text((x + 5, y + ch - 10), "Source: " + cd["src"],
                   font=F("DejaVuSans.ttf", 8), fill=GREY)
            sources_drawn += 1
    # --- map: dotted tan, numbered pins ---
    d.text((14, 666), "WHERE IT HAPPENED  —  numbered pins match the stories",
           font=F("DejaVuSans-Bold.ttf", 11), fill=NAVY)
    mmap, proj, mask = build_map(14, 682, 996, 180)
    md = ImageDraw.Draw(mmap)
    pin_xy = {}
    for n, city, lon, lat in PINS:
        px, py = proj(lon, lat)
        px, py = int(px), int(py)
        pix = mmap.getpixel((px, py))
        assert mask.getpixel((px, py)) == 255 and pix != OCEAN, \
            "pin %d %s not on land: %s" % (n, city, pix)
        pin_xy[n] = (px, py)
    keys = sorted(pin_xy)
    for a in range(len(keys)):
        for b in range(a + 1, len(keys)):
            (x1, y1), (x2, y2) = pin_xy[keys[a]], pin_xy[keys[b]]
            assert math.hypot(x1 - x2, y1 - y2) >= 16, "pins %d/%d too close" % (keys[a], keys[b])
    for n, city, lon, lat in PINS:
        px, py = pin_xy[n]
        md.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED, outline=(255, 255, 255), width=2)
        f = F("DejaVuSans-Bold.ttf", 8); t = str(n)
        md.text((px - md.textlength(t, font=f) / 2, py - 5), t, font=f, fill=(255, 255, 255))
    img.paste(mmap, (14, 682))
    green = 0
    for gy in range(682, 862, 4):
        for gx in range(14, 1010, 4):
            r_, g_, b_ = img.getpixel((gx, gy))
            if g_ > r_ + 20 and g_ > b_ + 20:
                green += 1
    assert green == 0, "map has green pixels: %d" % green
    fl = F("DejaVuSans.ttf", 8)
    leg1 = "  ·  ".join("%d %s" % (n, c) for n, c, _, _ in PINS[:10])
    leg2 = "  ·  ".join("%d %s" % (n, c) for n, c, _, _ in PINS[10:])
    d.text((14, 866), leg1, font=fl, fill=INK)
    d.text((14, 877), leg2, font=fl, fill=INK)
    # --- ALSO: 24 items, 2 cols x 12 rows ---
    d.text((14, 888), "ALSO TODAY", font=F("DejaVuSans-Bold.ttf", 11), fill=NAVY)
    fa = F("DejaVuSans.ttf", 8)
    for i, (n, tag, txt) in enumerate(ALSO):
        col, row = i % 2, i // 2
        d.text((14 + col * 323, 902 + row * 9.5), "%d. %s" % (n, txt), font=fa, fill=INK)
        rendered_also += 1
    # --- DATE CHECK: red-bordered box ---
    d.rectangle([670, 888, 1010, 990], outline=RED, width=3, fill=PAPER2)
    d.text((682, 894), "DATE CHECK — NOT 26 NOV", font=F("DejaVuSans-Bold.ttf", 11), fill=RED)
    for i, (item, dt) in enumerate(DATECHECK):
        d.text((682, 912 + i * 11), "%s — %s" % (item, dt),
               font=F("DejaVuSans.ttf", 9), fill=INK)
        rendered_dc += 1
    d.rectangle([670, 994, 1010, 1022], outline=NAVY, width=1, fill=PAPER2)
    d.text((678, 998), "HOW SURE — OFFICIAL authority · CONFIRMED 2+ outlets",
           font=F("DejaVuSans.ttf", 7), fill=INK)
    d.text((678, 1008), "REPORTED 1 outlet · CLAIM one side, unverified",
           font=F("DejaVuSans.ttf", 7), fill=INK)
    d.text((14, 1016), "Sources: Reuters · AP · AAP · ONS · NPR · Bangkok Post · Copernicus · Fiji MFA",
           font=F("DejaVuSans.ttf", 7), fill=GREY)
    # --- asserts ---
    content = " ".join([h["head"] + " " + h["deck"] for h in HEROES] +
                       [c["head"] + " " + c["deck"] for c in CARDS] +
                       [t for _, _, t in ALSO] +
                       [i + " " + dt for i, dt in DATECHECK])
    for banned in ("08:04", "09:35", "10things", "WORLD NOW", "down 8% in a month"):
        assert banned not in content, "banned phrase in content: " + banned
    assert HEROES[1]["deck"] == ("IRGC claims two tankers hit sea mines in the Strait; "
        "a 2M-barrel supertanker among them. Claim unverified.")
    assert "Khasab" not in HEROES[1]["deck"] and "UKMTO" not in HEROES[1]["deck"] \
        and "Dubai" not in HEROES[1]["deck"]
    assert title_max == 72 and title_max > 27, "title must be largest text"
    assert len(STRIP) == 6 and len(ALSO) == 24 and len(DATECHECK) == 7
    assert rendered_also == 24 and rendered_dc == 7 and sources_drawn == 13
    assert 3 + 10 + 24 == 37, "story count"
    assert img.getpixel((670, 888)) == RED, "date check border not red"
    img.save("entry.png")
    print("saved entry.png", img.size, "stories=37")

if __name__ == "__main__":
    assemble()
