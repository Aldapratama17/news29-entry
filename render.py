#!/usr/bin/env python3
"""29 November: adapt our news27 render2/red and render5/broadsheet pipeline.

Local DejaVu type, Pillow vector drawing, deterministic 2x supersampling.
News selection supplied by the user; no remote assets or submission actions.
"""
from pathlib import Path
import json
import math
import shutil
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / 'out'
OUT.mkdir(exist_ok=True)
S = 2
PAPER = (253, 249, 239)
INK = (22, 24, 28)
RED = (166, 24, 24)
RULE = (207, 198, 181)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


class Page:
    def __init__(self):
        self.im = Image.new('RGB', (1024*S, 1024*S), PAPER)
        self.d = ImageDraw.Draw(self.im)

    def box(self, xy, fill, outline=None, width=1):
        self.d.rectangle(tuple(round(v*S) for v in xy), fill=fill,
                         outline=outline, width=width*S)

    def line(self, points, fill=INK, width=3):
        self.d.line([(round(x*S), round(y*S)) for x, y in points],
                    fill=fill, width=width*S, joint='curve')

    def poly(self, points, fill=INK):
        self.d.polygon([(round(x*S), round(y*S)) for x, y in points], fill=fill)

    def ellipse(self, xy, fill=None, outline=INK, width=3):
        self.d.ellipse(tuple(round(v*S) for v in xy), fill=fill,
                       outline=outline, width=width*S)

    def text(self, x, y, value, size, color=INK, width=None):
        # Render bold glyphs at nominal size; condense only when requested.
        font = ImageFont.truetype(FONT, size*S)
        bounds = font.getbbox(value, anchor='lt')
        layer = Image.new('RGBA', (bounds[2]+8, bounds[3]+8))
        ImageDraw.Draw(layer).text((0, 0), value, font=font, fill=color, anchor='lt')
        if width and layer.width > width*S:
            layer = layer.resize((round(width*S), layer.height), Image.Resampling.LANCZOS)
        self.im.paste(layer, (round(x*S), round(y*S)), layer)

    def icon(self, kind, x, y, size, color=RED):
        def pt(a, b): return (x+a*size/100, y+b*size/100)
        def line(ps, w=4): self.line([pt(*p) for p in ps], color, w)
        def poly(ps): self.poly([pt(*p) for p in ps], color)
        def box(xy, fill=None, w=3):
            a, b = pt(xy[0], xy[1]); c, d = pt(xy[2], xy[3])
            self.box((a,b,c,d), fill, color, w)
        if kind == 'ballot':
            box((12,48,90,95), PAPER, 5)
            line([(25,58),(77,58)], 6)
            self.poly([pt(*p) for p in [(31,4),(75,14),(63,58),(20,47)]], PAPER)
            line([(31,4),(75,14),(63,58),(20,47),(31,4)])
            line([(35,29),(43,39),(61,22)], 5)
        elif kind == 'dish':
            line([(18,23),(25,50),(44,63),(69,61)], 5)
            line([(18,23),(69,61)], 3)
            line([(43,44),(77,17)], 4)
            self.ellipse((*pt(74,12),*pt(82,20)), color, color)
            line([(45,65),(39,88),(67,88)], 5)
            line([(79,33),(88,24),(88,9)], 3)
            line([(88,44),(99,30),(99,3)], 3)
        elif kind == 'jet':
            poly([(50,2),(57,37),(96,65),(96,74),(58,60),(57,84),
                  (72,94),(72,99),(50,92),(28,99),(28,94),(43,84),
                  (42,60),(4,74),(4,65),(43,37)])
        elif kind == 'school':
            poly([(3,40),(50,8),(97,40)])
            box((12,43,88,94), PAPER)
            box((42,62,59,94), color)
            for xx in (23, 70): box((xx,55,xx+10,68), color, 1)
            line([(50,9),(50,0),(74,0)], 3)
        elif kind == 'waves':
            for yy in (24,48,72):
                points = [(i, yy+6*math.sin(i*math.pi/23)) for i in range(0,101,2)]
                line(points, 5)
        elif kind == 'unity':
            line([(6,29),(26,16),(48,34),(64,24),(94,43)], 7)
            line([(8,54),(34,77),(47,73),(56,64),(66,57)], 7)
            line([(26,38),(43,27),(76,54),(69,68),(58,78),(48,83)], 7)
        elif kind == 'bag':
            box((12,28,88,95), PAPER, 4)
            line([(33,30),(33,12),(41,4),(59,4),(67,12),(67,30)], 4)
            self.text(x+size*.34,y+size*.42,'$',int(size*.44),color)
        elif kind == 'australia':
            poly([(8,31),(25,24),(36,8),(47,17),(59,12),(66,25),
                  (81,15),(94,40),(88,68),(72,78),(59,68),(43,78),
                  (29,66),(10,65)])
            self.ellipse((*pt(69,86),*pt(79,98)),color,color)

    def save(self, name):
        im = self.im.resize((1024,1024), Image.Resampling.LANCZOS)
        im.save(OUT/name, optimize=True)
        im.resize((300,300), Image.Resampling.LANCZOS).save(OUT/(Path(name).stem+'_300.png'))


def red_bulletin():
    p = Page()
    p.box((0,0,1024,118),RED)
    p.text(32,18,'RED BULLETIN',30,PAPER)
    p.text(724,20,'WORLD NEWS',26,PAPER,width=268)
    p.text(32,66,'SUNDAY, NOVEMBER 29, 2026',43,PAPER,width=960)
    p.box((0,118,1024,125),INK)
    p.text(28,150,'SPAIN VOTES',140,RED,width=968)
    p.text(34,277,'FAR RIGHT',48)
    p.text(34,332,'EYES POWER',48)
    p.icon('ballot',790,268,144)
    # Two broad political/security blocks, then three disaster blocks.
    p.box((28,411,996,419),RED)
    p.line([(512,436),(512,665)],RULE,2)
    p.text(34,440,'IRAN / STARLINK',34,RED,width=370)
    p.text(34,497,'REPORT: US BASES',36,width=439)
    p.text(34,543,'TARGETED',49,width=350)
    p.icon('dish',358,574,100)
    p.text(34,615,'VIA STARLINK',32,width=310)
    p.text(540,440,'ISRAEL',34,RED)
    p.text(540,496,'NETANYAHU',39,width=414)
    p.text(540,544,'UNITY APPEAL',39,width=422)
    p.text(540,609,'TO EISENKOT',32,width=300)
    p.icon('unity',890,591,80)
    p.line([(28,683),(996,683)],INK,4)
    for x in (351,674): p.line([(x,704),(x,953)],RULE,2)
    p.text(34,707,'MYANMAR',34,RED,width=294)
    p.text(365,707,'AFGHANISTAN',31,RED,width=294)
    p.text(691,707,'PERU / ECUADOR',28,RED,width=300)
    p.text(34,759,'59',105,RED)
    p.icon('jet',225,773,83)
    p.text(365,759,'10',105,RED)
    p.icon('school',553,783,88)
    p.text(691,762,'EL NIÑO',49,width=294)
    p.icon('waves',785,824,100)
    p.text(34,878,'CIVILIANS KILLED',27,width=295)
    p.text(34,920,'IN AIRSTRIKES',29,width=295)
    p.text(365,878,'KILLED IN',30)
    p.text(365,920,'SCHOOL BLAST',29,width=292)
    p.text(691,920,'FLOODS',38)
    p.box((0,974,1024,1024),RED)
    p.text(32,989,'29 NOVEMBER 2026',27,PAPER)
    p.text(692,989,'SIX TOP STORIES',24,PAPER,width=300)
    p.save('candidateA.png')


def broadsheet():
    p = Page()
    p.box((0,0,1024,8),INK)
    p.text(38,28,'THE WORLD IN ONE PAGE',53,width=948)
    p.text(38,96,'SUNDAY',25,RED)
    p.text(250,90,'29 NOVEMBER 2026',44,RED,width=736)
    p.box((36,151,988,156),INK)
    def kicker(x,y,w,label):
        p.box((x,y,x+w,y+36),RED)
        p.text(x+11,y+7,label,25,PAPER,width=w-22)
    kicker(36,176,176,'EUROPE')
    p.text(32,232,'SPAIN VOTES',125,RED,width=958)
    p.text(38,355,'FAR RIGHT EYES POWER',44,width=774)
    p.icon('ballot',864,341,99)
    p.line([(36,459),(988,459)],INK,4)
    kicker(36,479,230,'AMERICAS')
    p.line([(549,533),(549,672)],RULE,2)
    p.text(38,536,'US SHOPPERS SPEND',34,width=460)
    p.text(38,580,'$ BILLIONS',62,RED,width=461)
    p.text(38,651,'BLACK FRIDAY WEEKEND',24,width=460)
    p.text(576,537,'PERU / ECUADOR',30,width=403)
    p.text(576,585,'EL NIÑO',45,width=302)
    p.text(576,639,'FLOODS',43,width=280)
    p.icon('waves',889,593,88)
    p.line([(36,702),(988,702)],INK,4)
    for x in (350,674): p.line([(x,721),(x,959)],RULE,2)
    kicker(36,722,292,'ASIA')
    kicker(369,722,285,'MIDDLE EAST')
    kicker(695,722,293,'PACIFIC')
    p.text(38,775,'MYANMAR',32,RED,width=289)
    p.text(38,817,'59',88,RED)
    p.icon('jet',235,830,72)
    p.text(38,913,'KILLED IN',26)
    p.text(38,945,'AIRSTRIKES',26,width=290)
    p.text(370,775,'IRAN / STARLINK',27,RED,width=281)
    p.text(370,821,'REPORT:',35)
    p.text(370,867,'US BASES',35,width=282)
    p.text(370,913,'TARGETED',35,width=282)
    p.text(697,775,'AUSTRALIA',32,RED,width=287)
    p.text(697,826,'LABOR LOSES',32,width=286)
    p.text(697,872,'VICTORIA',38,width=286)
    p.icon('australia',884,919,63)
    p.box((0,985,1024,1024),RED)
    p.text(36,996,'SPAIN VOTES  /  STARLINK CLAIM  /  FLOODS  /  VICTORIA',23,PAPER,width=952)
    p.save('candidateB.png')


CRITIQUES = {
    'candidateA.png': [
        'Legibility at 300px: Spain and death tolls dominate; attribution and Eisenkot are smaller.',
        'Date: full Sunday date at top; 29 NOVEMBER 2026 repeated at bottom.',
        'Story count: six; one hero plus five discrete grid stories.',
        'Breadth: Europe, Middle East, South/Southeast Asia and South America; politics, security, disasters.',
        'Noise: flat paper, two ink colors and six simple pictograms; lower row is the densest area.',
    ],
    'candidateB.png': [
        'Legibility at 300px: hero, $ BILLIONS and 59 read clearly; bottom labels need closer attention.',
        'Date: 29 NOVEMBER 2026 prominent under masthead, with SUNDAY alongside.',
        'Story count: six across five regional sections; Americas contains two stories.',
        'Breadth: Americas, Europe, Asia, Middle East and Pacific; spending, elections, security and disasters.',
        'Noise: clean rules and red kickers; three-column bottom row is tighter than the upper half.',
    ],
}


def verify():
    summary = {}
    for name, critique in CRITIQUES.items():
        path = OUT/name
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            im.load()
            assert im.format == 'PNG' and im.size == (1024,1024)
            dimensions = list(im.size)
        size = path.stat().st_size
        assert size <= 1048576
        summary[name] = dict(bytes=size,dimensions=dimensions,self_critique=critique)
        print(f'{name}: {size:,} bytes | {dimensions[0]} x {dimensions[1]} | PIL verified')
        for i, line in enumerate(critique, 1): print(f'  {i}. {line}')
    (OUT/'self-check.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__ == '__main__':
    red_bulletin()
    broadsheet()
    # A is the default competition-filename copy; both candidates stay available.
    shutil.copyfile(OUT/'candidateA.png', OUT/'entry.png')
    verify()
