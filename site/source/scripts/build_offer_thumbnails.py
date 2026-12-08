#!/usr/bin/env python3
"""Build original, illustrative service thumbnails as self-contained SVGs.

These depict work and deliverables, never client results or product screenshots.
Brand-bearing services use their authentic logo files in the publishing layer.
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist' / 'assets' / 'offers'

NAVY = '#102d51'
BLUE = '#0758ef'
MID = '#6c8db5'
RULE = '#d5e1ef'
PALE = '#edf4fd'
TEAL = '#45bdc4'


def rect(x, y, w, h, fill='white', r=5, stroke=None, extra=''):
    border = f' stroke="{stroke}"' if stroke else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"{border}{extra}/>'


def line(x1, y1, x2, y2, color=RULE, width=3, extra=''):
    return f'<path d="M{x1} {y1}H{x2}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{extra}/>' if y1 == y2 else f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{extra}/>'


def circle(x, y, r, fill, extra=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{extra}/>'


def text(x, y, value, size=13, fill=NAVY, weight=700, extra=''):
    return f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}"{extra}>{escape(value)}</text>'


def path(d, fill='none', stroke=None, width=2, extra=''):
    border = f' stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ''
    return f'<path d="{d}" fill="{fill}"{border}{extra}/>'


def group(content, extra=''):
    return f'<g {extra}>{content}</g>'


def browser(x, y, w, h, title='', dark=False):
    top = NAVY if dark else '#f5f8fd'
    result = rect(x, y, w, h, 'white', 7, RULE, ' filter="url(#shadow)"')
    result += path(f'M{x+7} {y}H{x+w-7}Q{x+w} {y} {x+w} {y+7}V{y+25}H{x}V{y+7}Q{x} {y} {x+7} {y}Z', top)
    for n in range(3):
        result += circle(x+12+n*9, y+12, 2, '#8fabcf' if dark else '#b2c5df')
    if title:
        result += text(x+48, y+16, title, 9, 'white' if dark else MID, 700, ' letter-spacing="1"')
    return result


def strategy():
    sheet = rect(48, 37, 284, 214, 'white', 6, RULE, ' filter="url(#shadow)"')
    sheet += text(68, 66, 'ACTION PLAN', 14, NAVY, 700, ' letter-spacing="1.2"')
    sheet += line(68, 79, 157, 79, BLUE, 4)
    sheet += line(68, 96, 285, 96, RULE, 3)
    sheet += line(68, 106, 254, 106, RULE, 3)
    sheet += path('M88 180H157V147H237V196H295', stroke='#b4c9e5', width=3)
    for x,y,c in [(88,180,BLUE),(157,147,TEAL),(237,196,NAVY)]:
        sheet += circle(x,y,7,c)+circle(x,y,3,'white')
    for x,y,w,c in [(68,133,69,PALE),(162,172,57,'#e4f6f6'),(243,137,64,PALE)]:
        sheet += rect(x,y,w,35,c,3)
        sheet += line(x+10,y+12,x+w-12,y+12,MID,3)
        sheet += line(x+10,y+23,x+w-22,y+23,'#bdcfe6',3)
    sheet += line(68,225,165,225,RULE,3)
    pen = rect(340,90,8,122,NAVY,3)+path('M340 212L344 225L348 212Z', '#7896bb')+rect(340,94,8,15,BLUE,1)
    sticky = rect(24,202,62,54,'#d7edf8',2,extra=' filter="url(#shadow)"')+line(35,219,72,219,MID,3)+line(35,231,61,231,MID,3)
    return group(sheet,'transform="rotate(-5 190 144)"')+group(pen,'transform="rotate(16 344 150)"')+group(sticky,'transform="rotate(8 55 229)"')


def management():
    body = browser(40,37,308,193,'BUSINESS REVIEW',True)
    body += rect(59,78,128,98,PALE,3)
    body += line(74,159,169,159,'#b8cce6',2)
    for x,y,h,c in [(80,128,30,'#9ebfee'),(104,111,47,'#69a4f7'),(128,122,36,BLUE),(152,96,62,NAVY)]:
        body += rect(x,y,13,h,c,2)
    body += line(61,195,168,195,MID,4)+line(61,208,141,208,RULE,3)
    for x,w in [(207,119),(207,99),(207,109)]:
        y=83+[119,99,109].index(w)*42
        body += circle(x+7,y+10,7,'#e3efff')
        body += path(f'M{x+4} {y+10}l2 3 5-6',stroke=BLUE,width=2)
        body += line(x+25,y+7,x+w,y+7,MID,3)
        body += line(x+25,y+18,x+w-20,y+18,RULE,3)
    book = rect(60,208,114,64,NAVY,4,extra=' filter="url(#shadow)"')+rect(72,208,7,64,BLUE,0)
    book += text(90,234,'NEXT',12,'white')+line(91,247,147,247,'#779bbd',3)
    body += group(book,'transform="rotate(-7 117 240)"')
    body += circle(308,237,30,'white',' stroke="#b7cbe5" stroke-width="2" filter="url(#shadow)"')
    body += circle(308,228,8,'#b5cbea')+path('M291 254c0-19 34-19 34 0Z',BLUE)
    return body


def landing():
    body=browser(44,27,228,244,'LANDING PAGE')
    body+=rect(57,66,202,91,NAVY,3)
    body+=line(72,87,142,87,'white',7)+line(72,101,127,101,'white',7)
    body+=line(72,118,143,118,'#7798c0',3)+rect(72,130,58,14,BLUE,3)
    body+=circle(218,108,27,'#3068b1')+path('M197 109l20-22 20 22-20 22Z','#7cc9e0')
    for x in [59,126,193]:
        body+=rect(x,169,62,43,PALE,3)+rect(x+9,178,22,5,'#a4bfdf',2)+line(x+9,193,x+48,193,RULE,3)
    body+=line(61,229,240,229,RULE,4)+line(61,241,209,241,RULE,4)
    phone=rect(251,88,100,180,NAVY,13,extra=' filter="url(#shadow)"')+rect(258,100,86,151,'white',7)
    phone+=rect(280,94,41,4,'#7693bb',2)+rect(266,113,70,64,'#e4f0fd',3)
    phone+=circle(302,144,20,BLUE)+path('M290 145l11-13 12 13-12 13Z','#9eddf1')
    phone+=line(266,190,328,190,NAVY,4)+line(266,201,320,201,RULE,3)+line(266,211,325,211,RULE,3)
    phone+=rect(266,225,70,15,BLUE,3)+line(285,258,317,258,'#7894b9',3)
    return body+phone


def corporate():
    body=path('M70 70H329V224H70Z','#dce8f7')
    body+=browser(103,30,249,173,'COMPANY')
    body+=rect(118,69,219,57,NAVY,2)+line(131,86,237,86,'white',5)+line(131,99,203,99,'#a6c4e8',3)
    body+=rect(277,79,44,35,'#326aaf',2)
    for x in [119,194,269]:
        body+=rect(x,138,67,42,PALE,2)+line(x+8,149,x+46,149,'#9ab6da',3)+line(x+8,160,x+54,160,RULE,3)
    front=browser(42,99,204,167,'ABOUT US',True)
    front+=line(58,141,147,141,NAVY,6)+line(58,155,124,155,NAVY,6)
    front+=rect(167,136,63,54,'#d8e8fa',2)+path('M176 180l14-22 11 12 11-20 10 30Z','#76a4db')
    front+=line(58,177,143,177,RULE,3)+line(58,188,137,188,RULE,3)
    front+=line(58,213,225,213,RULE,3)+line(58,224,225,224,RULE,3)+line(58,235,201,235,RULE,3)
    badge=rect(272,213,83,51,'white',4,RULE,' filter="url(#shadow)"')
    badge+=rect(284,225,18,24,BLUE,2)+rect(307,225,33,5,NAVY,2)+line(308,237,340,237,RULE,3)+line(308,246,330,246,RULE,3)
    return body+front+group(badge,'transform="rotate(5 314 239)"')


def brand():
    poster=rect(39,38,169,226,NAVY,3,extra=' filter="url(#shadow)"')
    poster+=text(57,65,'BRAND',16,'white',700,' letter-spacing="1.6"')
    poster+=line(58,76,133,76,'#b3cceb',3)
    poster+=circle(124,153,48,BLUE)+circle(124,153,29,NAVY)+path('M123 105v48h48A48 48 0 0 0 123 105Z',TEAL)
    poster+=line(58,222,174,222,'white',5)+line(58,236,139,236,'#9cbbe3',4)
    swatches=''
    for dx,angle,colors in [(0,-10,[NAVY,BLUE,TEAL]),(12,4,['#37628f','#79adef','#daedff']),(24,15,['#9bb4d2','#d6e3f4','#f7faff'])]:
        piece=rect(227+dx,44,81,157,'white',3,RULE,' filter="url(#shadow)"')
        for j,color in enumerate(colors): piece+=rect(234+dx,52+j*43,67,36,color,1)
        swatches+=group(piece,f'transform="rotate({angle} {267+dx} 194)"')
    card=rect(205,212,149,57,'white',3,RULE,' filter="url(#shadow)"')
    card+=rect(219,225,28,28,BLUE,2)+path('M226 245l7-13 7 13',stroke='white',width=2)
    card+=line(261,231,333,231,NAVY,4)+line(261,243,323,243,RULE,3)+line(261,252,306,252,RULE,3)
    return group(poster,'transform="rotate(-4 123 151)"')+swatches+group(card,'transform="rotate(4 280 241)"')


def requirements():
    body=rect(30,31,322,215,'white',6,RULE,' filter="url(#shadow)"')
    body+=text(48,55,'WORKFLOW',13,NAVY,700,' letter-spacing="1"')+line(49,66,158,66,RULE,3)
    body+=path('M97 122H150M191 122H237M273 141V182H192M150 182H97V141',stroke='#91afd5',width=3)
    body+=rect(61,96,72,47,PALE,4,'#bdd0e8')+rect(151,96,76,47,BLUE,4)
    body+=rect(248,96,72,47,PALE,4,'#bdd0e8')+rect(151,161,76,42,'#e3f5f5',4,'#a8d8db')
    for x,y,c,w in [(75,109,MID,40),(163,109,'white',51),(260,109,MID,44),(164,174,'#4a8d96',45)]:
        body+=line(x,y,x+w,y,c,4)+line(x,y+11,x+w-11,y+11,c,2)
    body+=circle(97,182,7,NAVY)+line(49,224,173,224,RULE,3)
    clip=rect(244,178,113,94,'#fbfdff',4,'#b9cfe8',' filter="url(#shadow)"')+rect(276,172,50,14,NAVY,3)
    for y in [199,220,241]:
        clip+=rect(256,y,10,10,'white',1,'#91aed4')+path(f'M258 {y+5}l3 3 5-6',stroke=BLUE,width=2)+line(276,y+5,340,y+5,RULE,3)
    return body+group(clip,'transform="rotate(6 300 223)"')


def business_system():
    body=browser(28,37,341,226,'WORKSPACE',True)
    body+=rect(29,62,64,199,'#f0f5fc',0)
    body+=circle(60,84,11,BLUE)
    for y in [113,136,159,182,205]:
        body+=rect(42,y,8,8,'#a0b9d9',2)+line(57,y+4,78,y+4,'#a0b9d9',3)
    body+=line(110,82,206,82,NAVY,5)
    for x in [110,193,276]:
        body+=rect(x,98,76,43,PALE,3)+line(x+9,111,x+41,111,'#91b1db',3)+line(x+9,127,x+58,127,BLUE,5)
    body+=rect(110,154,242,20,'#e7f0fc',2)
    for y in [164,189,214,239]:
        body+=line(120,y,163,y,MID if y==164 else '#bbcde4',3)
        body+=line(182,y,235,y,MID if y==164 else '#bbcde4',3)
        body+=rect(255,y-5,43,10,'#9bc6fa' if y==164 else '#d1e6f5',5)
        body+=circle(329,y,3,'#aac1df')
        if y!=164: body+=line(111,y+12,351,y+12,'#e7eef7',1)
    return body


def platform():
    body=browser(26,45,264,216,'ONLINE STORE')
    body+=line(44,88,124,88,NAVY,6)+line(44,102,172,102,RULE,3)
    for x in [43,122,201]:
        body+=rect(x,119,69,83,PALE,3)
    # Simple packaging silhouettes convey a catalogue without invented brands.
    body+=rect(59,141,37,45,BLUE,3)+path('M68 143v-8c0-13 19-13 19 0v8',stroke=BLUE,width=4)
    body+=rect(144,145,25,40,'#80b3e6',6)+rect(150,134,13,14,NAVY,2)
    body+=path('M217 145l11-12h15l13 12-6 11-5-4v33h-20v-33l-5 4Z',TEAL)
    for x in [44,123,202]:
        body+=line(x,215,x+51,215,MID,3)+line(x,226,x+33,226,RULE,3)
    checkout=rect(248,101,125,172,'white',6,'#b8cce6',' filter="url(#shadow)"')
    checkout+=text(263,126,'CHECKOUT',10,NAVY,700,' letter-spacing=".8"')
    for y,c in [(141,BLUE),(175,TEAL)]:
        checkout+=rect(263,y,23,25,PALE,2)+rect(270,y+5,10,15,c,2)
        checkout+=line(295,y+6,355,y+6,MID,3)+line(295,y+16,337,y+16,RULE,3)
    checkout+=line(263,212,357,212,RULE,1)+line(264,225,307,225,NAVY,3)+line(334,225,356,225,NAVY,3)
    checkout+=rect(263,241,94,18,BLUE,3)
    return body+group(checkout,'transform="rotate(3 311 187)"')


def ai_planning():
    body=rect(31,55,142,197,NAVY,5,extra=' filter="url(#shadow)"')
    body+=text(47,82,'WORK AUDIT',11,'white',700,' letter-spacing="1"')
    for y in [100,136,172,208]:
        body+=rect(47,y,22,22,'#294d7a',3)+line(80,y+6,151,y+6,'#82a7d5',3)+line(80,y+16,131,y+16,'#537ba9',3)
    body+=path('M160 154H194M239 154H300V99M300 154V224',stroke='#adc7e6',width=3)
    body+=rect(183,120,69,69,BLUE,15,extra=' filter="url(#shadow)"')+text(200,165,'AI',28,'white')
    for y,c in [(48,PALE),(118,'#e2f5f5'),(188,PALE)]:
        body+=rect(276,y,91,58,'white',4,'#c1d4ea',' filter="url(#shadow)"')
        body+=rect(286,y+10,24,35,c,2)+line(319,y+16,355,y+16,MID,3)+line(319,y+27,349,y+27,RULE,3)+line(319,y+38,340,y+38,RULE,3)
    body+=circle(202,45,17,'#e1ecfb')+path('M194 45l6 6 10-12',stroke=BLUE,width=3)
    return body


def ai_implementation():
    body=browser(30,35,309,225,'KNOWLEDGE ASSIST',True)
    body+=rect(45,77,87,57,PALE,4)+rect(55,87,16,26,'white',2,'#c0d2ea')
    body+=line(79,93,120,93,MID,3)+line(79,104,112,104,RULE,3)+line(56,122,117,122,RULE,3)
    body+=path('M156 87h159v48H175l-19 11V87Z','#e7f1fe')
    body+=line(170,103,296,103,MID,3)+line(170,116,276,116,MID,3)
    body+=circle(63,165,18,BLUE)+text(53,171,'AI',16,'white')
    body+=path('M91 148h226v62H91V182l-12-11 12-11Z',BLUE)
    body+=line(106,164,297,164,'white',4)+line(106,178,275,178,'#b9d9ff',3)+line(106,191,239,191,'#b9d9ff',3)
    body+=rect(47,226,270,20,'#f4f8fd',3,RULE)+line(59,236,156,236,'#afc5e2',3)+circle(304,236,6,BLUE)
    paper=rect(308,75,62,85,'white',3,'#b6cce7',' filter="url(#shadow)"')
    paper+=rect(320,88,23,19,'#dfecfc',2)+line(321,118,356,118,MID,3)+line(321,130,356,130,RULE,3)+line(321,142,347,142,RULE,3)
    return body+group(paper,'transform="rotate(8 340 117)"')


def ai_adoption():
    body=rect(68,30,283,161,NAVY,7,extra=' filter="url(#shadow)"')
    body+=text(87,55,'AI WORKSHOP',13,'white',700,' letter-spacing="1.1"')
    body+=rect(90,75,71,71,BLUE,13)+text(107,120,'AI',30,'white')
    body+=line(179,88,326,88,'#7a9bc4',4)+line(179,102,299,102,'#537ba9',3)
    for x,c in [(179,'#dceaff'),(232,'#8bb7ee'),(285,TEAL)]:
        body+=rect(x,121,41,27,c,3)
    body+=line(221,134,231,134,'#8aadd9',2)+line(274,134,284,134,'#8aadd9',2)
    body+=line(88,169,220,169,'#537ba9',3)
    # Learners and their laptops, seen from behind, keep the teaching scene clear.
    body+=circle(91,212,17,'#b7cde7')+path('M57 276v-30c0-32 69-32 69 0v30Z','#89abda')
    body+=circle(190,210,19,'#b7cde7')+path('M153 276v-30c0-34 74-34 74 0v30Z',BLUE)
    body+=circle(288,214,16,'#c9d9eb')+path('M257 276v-29c0-29 64-29 64 0v29Z','#3c658f')
    body+=line(30,278,370,278,'#b5cbe5',3)
    book=rect(317,210,53,60,'white',3,'#b1c8e5',' filter="url(#shadow)"')
    book+=line(326,223,359,223,BLUE,4)+line(326,236,359,236,RULE,3)+line(326,247,352,247,RULE,3)+line(326,258,355,258,RULE,3)
    return body+group(book,'transform="rotate(8 343 241)"')


SCENES = {
    'strategy-planning': ('課題整理・実行計画づくりのイメージ', strategy),
    'management-support': ('経営課題を定期的に振り返り、改善する支援のイメージ', management),
    'landing-page': ('商品・サービスを伝えるランディングページ制作のイメージ', landing),
    'corporate-website': ('企業情報を整理した複数ページのWebサイト制作のイメージ', corporate),
    'brand-creative': ('配色・グラフィック・広告をそろえるブランド制作のイメージ', brand),
    'requirements-planning': ('業務フローと要件を整理するイメージ', requirements),
    'business-system': ('情報を一覧で管理する業務システムのイメージ', business_system),
    'service-platform': ('商品一覧と購入導線をつなぐECサイトのイメージ', platform),
    'ai-workflow-planning': ('日々の業務からAIを活用する場面を整理するイメージ', ai_planning),
    'ai-implementation': ('社内文書を参照するAIアシスタントのイメージ', ai_implementation),
    'ai-adoption': ('AIの使い方を学ぶ社内研修のイメージ', ai_adoption),
}


def render(title, artwork):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300" role="img" aria-labelledby="title desc">'
            f'<title id="title">{escape(title)}</title><desc id="desc">サービス内容を表す説明用の図。実際の導入事例や製品画面ではありません。</desc>'
            '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#f8fbff"/><stop offset="1" stop-color="#e8f1fc"/></linearGradient>'
            '<filter id="shadow" x="-30%" y="-30%" width="160%" height="180%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#214c82" flood-opacity=".13"/></filter></defs>'
            '<rect width="400" height="300" fill="url(#bg)"/>' + artwork + '</svg>\n')


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, (title, draw) in SCENES.items():
        (OUT / f'{slug}.svg').write_text(render(title, draw()), encoding='utf-8')
    return len(SCENES)


if __name__ == '__main__':
    print(f'Built {build()} service thumbnail SVGs.')
