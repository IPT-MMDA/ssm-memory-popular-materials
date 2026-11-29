"""Create original explanatory SVGs and an exact-step GIF from exported demo data.
Requires Python 3 and Pillow. No external image or font downloads.
Run node scripts/export-demo.mjs first.
"""
from pathlib import Path
from html import escape
import json
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
INK, MUTED, BLUE, GREEN, DARK = '#172c3d', '#526575', '#1458d4', '#d6f882', '#102234'

def text(x, y, content, size=24, color=INK, weight='400', anchor='start'):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(content)}</text>'

def rect(x,y,w,h,fill,rx=8,stroke='none'):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>'

def path(d, color='#7e93a5', width=2, arrow=True):
    marker=' marker-end="url(#arrow)"' if arrow else ''
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{marker}/>'

def svg(name,w,h,body,title,desc):
    content=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>
<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto-start-reverse"><path d="M0 0L8 4L0 8" fill="#7e93a5"/></marker></defs>
<g font-family="Inter,Segoe UI,DejaVu Sans,Arial,sans-serif">{body}</g></svg>'''
    (ASSETS/name).write_text(content)

# Cover: all inputs lead into one fixed-shape state, not a growing token archive.
b=rect(0,0,880,670,DARK,12)
for x in range(30,880,40):
    for y in range(30,670,40):
        b+=f'<circle cx="{x}" cy="{y}" r="1" fill="#294055"/>'
b+=text(42,58,'ПОТІК ЗМІНЮЄТЬСЯ. ФОРМА СТАНУ — НІ.',17,'#bed1e1','600')
for i,label in enumerate(['x₁','x₂','x₃','xₜ']):
    x=50+i*184
    b+=rect(x,112,142,72,GREEN if i==3 else '#233d54',6,'#526a7d')
    b+=text(x+71,159,label,35,DARK if i==3 else '#dfebf6','400','middle')
    if i<3:b+=path(f'M{x+145} 148 H{x+178}')
b+=text(48,220,'ВХОДИ В ПОРЯДКУ ПОСЛІДОВНОСТІ',14,'#a8c0d3')
b+=path('M673 187 V257 Q673 282 645 282 H466 V317', '#7e93a5',2)
b+=rect(245,320,365,219,'#1b354c',10,'#5f7c92')
b+=text(270,361,'hₜ',38,'#edf6fc')
b+=text(330,356,'ПОТОЧНИЙ СТАН',14,'#c2d4e2','600')
colors=['#2a5684','#458bcb','#6bb7f4','#294d6c','#386e9b','#264862','#4e95cb','#75baff','#203c53','#5aa2d8','#2d5f88','#396e9b']
for i,c in enumerate(colors):b+=rect(285+(i%6)*46,389+(i//6)*53,37,42,c,4)
b+=text(48,389,'hₜ₋₁',35,'#d7e7f3')
b+=text(48,424,'попередній',17,'#a8c0d3')+text(48,448,'стан',17,'#a8c0d3')
b+=path('M153 394 H229')
b+=path('M616 426 H705')+text(743,438,'yₜ',38,GREEN,'400','middle')
b+=text(695,472,'зчитування',16,'#a8c0d3')
b+=text(282,509,'оновлення на кожному кроці',16,'#c1d5e4')
b+=rect(48,581,784,47,'#1b354c',5)+text(440,612,'Робочий підсумок історії · не копія всіх входів',19,'#bcd2e3','400','middle')
svg('memory-stream.svg',880,670,b,'Пам’ять Mamba як поточний стан','Послідовні входи оновлюють спільний стан фіксованої форми; вихід зчитується зі стану.')

b=rect(0,0,1160,420,'#f3f6fa',8)
for x,num,title,formula,note1,note2 in [
 (30,'A','ЗБЕРЕГТИ','Āₜ ⊙ hₜ₋₁','Частина попереднього','стану переходить далі.'),
 (425,'B','ДОДАТИ','+ B̄ₜ xₜ','Новий запис змінює','поточний стан hₜ.'),
 (820,'C','ПРОЧИТАТИ','Cₜ · hₜ + D xₜ','Зі стану та входу','обчислюємо вихід yₜ.')]:
    b+=rect(x,48,310,320,'#fff',9,'#dce3ea')
    b+=rect(x+23,70,40,40,BLUE,5)+text(x+43,99,num,21,'#fff','600','middle')
    b+=text(x+24,150,title,18,INK,'700')
    b+=text(x+24,216,formula,31,BLUE)
    b+=text(x+24,284,note1,19,MUTED)+text(x+24,313,note2,19,MUTED)
b+=path('M350 211 H409')+path('M745 211 H804')
svg('state-update.svg',1160,420,b,'Три частини кроку SSM','Утримати частину старого стану, додати новий запис, прочитати вихід.')

b=rect(0,0,1160,650,'#f3f6fa',8)
b+=text(35,45,'ОДИН БЛОК MAMBA-1',20,INK,'650')
b+=text(35,77,'Обчислення зліва направо; residual-шлях проходить знизу.',17,MUTED)
b+=text(35,307,'x',28,INK)+path('M57 300 H99')
def box(x,y,w,h,label,fill='#fff',labelcolor=INK):
    return rect(x,y,w,h,fill,7,'#b6c6d4')+text(x+w/2,y+h/2+8,label,23,labelcolor,'500','middle')
b+=box(110,267,140,66,'Norm')+path('M253 300 H283')
b+=box(295,267,170,66,'Linear')+path('M468 300 H509')
b+=path('M510 300 V195 H548')+box(560,162,160,66,'Causal conv')
b+=path('M722 195 H748')+box(760,162,95,66,'SiLU')
b+=path('M857 195 H886')+box(900,151,210,88,'Selective SSM',BLUE,'#fff')
b+=text(1005,274,'Δₜ, Bₜ, Cₜ ← вхід',17,BLUE,'500','middle')
b+=text(1005,302,'hₜ ← оновлення',17,BLUE,'500','middle')
b+=path('M1005 241 V346')
b+=path('M510 300 V451 H678')+box(690,418,110,66,'SiLU')
b+=path('M803 451 H1005 V392')
b+=text(560,493,'друга гілка: вихідний gate',17,MUTED)
b+='<circle cx="1005" cy="369" r="21" fill="#d6f882" stroke="#7d9654"/>'
b+=text(1005,378,'×',29,INK,'400','middle')
b+=path('M1028 369 H1132 V530 H1109')+box(900,500,210,66,'Linear out')
b+=path('M1005 568 V589')
b+=path('M76 300 V610 H982')
b+=text(110,595,'RESIDUAL · ВХІД БЛОКА',16,MUTED)
b+='<circle cx="1005" cy="610" r="21" fill="#fff" stroke="#9bafc0"/>'
b+=text(1005,619,'+',29,INK,'400','middle')+path('M1028 610 H1091')+text(1103,620,'out',23,INK)
b+=text(35,145,'Згортка: короткий локальний буфер.',18,MUTED)
b+=text(35,177,'SSM: стан для перенесення інформації далі.',18,MUTED)
svg('mamba-block.svg',1160,650,b,'Архітектура блока Mamba-1','Вхід після нормалізації й проєкції проходить через коротку causal convolution та selective SSM, поєднується з другою гілкою gate, проходить вихідну проєкцію і додається до residual.')
svg('favicon.svg',64,64,rect(0,0,64,64,DARK,12)+''.join(rect(12+i*11,16+(i*6),6,32-i*6,GREEN,1) for i in range(4)),'SSM просто','Знак матеріалу.')

# Raster animation: discrete model steps only, no fabricated in-between states.
data=json.loads((ASSETS/'demo-data.json').read_text())
steps=data['steps']
FONT=Path('/usr/share/fonts/truetype/dejavu')
def font(size,bold=False):return ImageFont.truetype(str(FONT/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),size)
def rgba(hexcolor):return tuple(int(hexcolor.lstrip('#')[i:i+2],16) for i in (0,2,4))
linecolors=['#7bb9ff','#d6f882','#e9a06e','#bda4f0']
def frame(index):
    im=Image.new('RGB',(1080,620),DARK);draw=ImageDraw.Draw(im)
    draw.text((38,24),'ЯК ОНОВЛЮЄТЬСЯ СТАН SSM',font=font(25,True),fill='#eff7fc')
    draw.text((38,67),'Навчальне ядро: ручні параметри, не навчена Mamba',font=font(16),fill='#b4cada')
    current=steps[index-1] if index else None
    label=f'Крок {index:02d} / 12'
    draw.text((822,28),label,font=font(20,True),fill=GREEN)
    event=current['event']['label'] if current else 'Початковий нульовий стан'
    draw.text((38,112),event,font=font(22),fill=GREEN)
    delta=f"{current['delta']:.3f}" if current else '—'
    y=f"{current['y']:.3f}" if current else '0.000'
    draw.text((620,114),f'Δ = {delta}     y = {y}',font=font(20),fill='#d2e4f1')
    values=current['h'] if current else [0]*4
    for i,value in enumerate(values):
        x=38+i*259
        draw.rounded_rectangle((x,169,x+233,283),8,fill='#1c354b',outline='#4c677d')
        draw.text((x+17,181),f'h{i+1}   λ = {abs(data["A"][i]):g}',font=font(16),fill=linecolors[i])
        draw.text((x+17,218),f'{value:+.4f}',font=font(29,True),fill='#eff6fc')
    draw.text((38,309),'ТРАЄКТОРІЇ КОМПОНЕНТІВ СТАНУ',font=font(14,True),fill='#b4cada')
    left,top,w,height=60,350,950,170
    def xy(t,v):return (left+t*w/12,top+height*.75-v*85)
    for v in [-.5,0,.5,1]:
        ya=xy(0,v)[1]
        draw.line((left,ya,left+w,ya),fill='#2d4357',width=1)
        draw.text((left-44,ya-8),f'{v:g}',font=font(12),fill='#9cb5c9')
    for t in range(13):
        if t and steps[t-1]['event']['signal']:
            draw.ellipse((xy(t,0)[0]-3,top+height+10,xy(t,0)[0]+3,top+height+16),fill=GREEN)
        draw.text((xy(t,0)[0]-6,top+height+21),str(t),font=font(12),fill='#b0c7d9')
    if index:
        for i,c in enumerate(linecolors):
            points=[xy(0,0)]+[xy(t+1,steps[t]['h'][i]) for t in range(index)]
            draw.line(points,fill=c,width=3)
            px,py=points[-1];draw.ellipse((px-4,py-4,px+4,py+4),fill=c)
        xx=xy(index,0)[0];draw.line((xx,top-10,xx,top+height+3),fill='#7b94aa',width=1)
    draw.text((38,584),'h ← exp(ΔA) ⊙ h + ΔBx       ·       y = C · h + 0,1x',font=font(17),fill='#d5e4ef')
    return im

frames=[frame(i) for i in range(13)]
frames[4].save(ASSETS/'memory-walkthrough-poster.png',optimize=True)
palette=frames[4].quantize(colors=128).getpalette()
master=Image.new('P',(1,1));master.putpalette(palette)
palframes=[im.quantize(palette=master,dither=Image.Dither.NONE) for im in frames]
palframes[0].save(ASSETS/'memory-walkthrough.gif',save_all=True,append_images=palframes[1:],duration=[1100]*12+[2300],loop=0,optimize=True,disposal=2)
print('Created 4 SVG assets, a 13-step GIF, and its PNG poster.')
