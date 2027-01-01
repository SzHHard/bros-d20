"""Зимняя панорама Черноморозья. Рисунки улиц, домиков и причалов для обеих карт."""
import math
import random


def _use(name, x, y, size=1, angle=0, color='none'):
    turn = f' rotate({angle})' if angle else ''
    return (f'<use href="#city-{name}" transform="translate({x:.1f} {y:.1f})'
            f'{turn} scale({size})" fill="{color}"/>')


def _shape(name, body):
    return f'<g id="city-{name}">{body}</g>'


def _window_grid(xs, ys):
    return ''.join(_use('window', x, y) for y in ys for x in xs)


# Фасады получают цвет в момент размещения. Свет и снег падают на них слева.
def _definitions():
    return ''.join((
        '''<linearGradient id="city-sea" x1="0.2" y1="0" x2=".62" y2="1">
          <stop stop-color="#4e899c"/><stop offset=".7" stop-color="#81b5be"/><stop offset="1" stop-color="#afcfd0"/>
        </linearGradient>
        <linearGradient id="city-land" x1="0" y1="1" x2=".7" y2="0">
          <stop stop-color="#d7d9ca"/><stop offset=".45" stop-color="#f7eadd"/><stop offset="1" stop-color="#f4efdd"/>
        </linearGradient>
        <linearGradient id="city-roof">
          <stop stop-color="#fffdf5"/><stop offset="1" stop-color="#d1e2e2"/>
        </linearGradient>
        <radialGradient id="city-glow">
          <stop stop-color="#ffe59c" stop-opacity=".93"/><stop offset="1" stop-color="#ffa040" stop-opacity="0"/>
        </radialGradient>
        <pattern id="city-rake" width="5" height="5" patternUnits="userSpaceOnUse">
          <path d="M0 5L5 0" stroke="#343534" stroke-width=".7" opacity=".45"/>
        </pattern>''',
        _shape('window', '''
          <path d="M0 0v-8q2-3 4 0V0Z" stroke="#534841" stroke-width="1" fill="#624731"/>
          <path d="M1 0v-7h2v7" fill="#ffd377" stroke="none"/>
          <path d="M-1 0h6M0-4h4" stroke="#514034" stroke-width=".9"/>
        '''),
        _shape('villa', '''
          <path d="M-20-6 27-13 44-4 26 4-13 7Z" fill="#6f9096" opacity=".35" stroke="none"/>
          <path d="M-21-24V1l28 3v-26L-7-38Z"/>
          <path d="M7-23V4l17-6v-26" fill="#906e5a"/>
          <path d="M7-23V4l17-6v-26" fill="url(#city-rake)" stroke="none"/>
          <path d="M-21-3 7 0l17-5M-21-13 7-10l17-6" stroke-width=".8" fill="none"/>
          <path d="M-10 2v-9q3-5 6 0V3" fill="#504635"/>
          <path d="m-13 4 13 1M-13 6l13 1" stroke="#a09c85"/>
          <path d="M12-7V-12L14-13V-8M18-8V-14L20-15V-9" stroke-width=".9" fill="#edb665"/>'''
          + _window_grid([-18, -9, 0], [-15]) + '''
          <path d="M-25-22-9-41 11-46 29-27 8-19-9-36Z" fill="#904535"/>
          <path d="M-26-24-9-43 10-48 29-30 8-23-9-39Z" fill="url(#city-roof)"/>
          <path d="m-9-43 16 17M-4-41 8-30M16-31l10-3" fill="none" stroke-width=".7" stroke="#8eacb1"/>
          <path d="M8-42v-9h5v11m-6-11h7" fill="#ae6249"/>
          <circle cx="-8" cy="-28" r="2.8" fill="#ffd284"/>
        '''),
        _shape('block', '''
          <path d="M-30 0 30-10 51-4 27 5-18 6Z" fill="#6f9096" opacity=".36" stroke="none"/>
          <path d="M-30-34V0H16V-34Z"/>
          <path d="M16 0V-35L30-41V-5Z" fill="#9a775c"/>
          <path d="M16 0V-35L30-41V-5Z" fill="url(#city-rake)" stroke="none"/>
          <path d="M-32-16h49l13-5M-30-2H16l14-5M-28-32v29M12-32v29" stroke="#71614c" stroke-width="1" fill="none"/>
          <path d="M-11 0v-9q4-8 8 0v9M-20-1v-8q-3-6-5 0v8M5-1v-8q3-6 5 0v8" fill="#544539"/>
          <path d="M19-25l8-4m-7 13v6m6-8v6" stroke-width="2" fill="none"/>'''
          + _window_grid([-24, -14, -4, 5], [-20]) + '''
          <path d="M-32-31 17-30 33-38 19-53H-17Z" fill="#91492d"/>
          <path d="M-32-35H17L33-42 19-55H-17Z" fill="url(#city-roof)"/>
          <path d="M17-35l2-20L33-42Z" fill="#9fbabd" stroke-width="1"/>
          <path d="M-22-42H17M-27-38H3" stroke="#9ebbc1" stroke-width=".8"/>
          <path d="M-12-46v-2l5-6 6 6v3h-11Z" fill="#ae5a39"/>
          <path d="M-9-46v-3h4v3Z" fill="#efc565" stroke-width=".8"/>
          <path d="M9-50v-10h4v11M8-60h6" fill="#ab644a"/>
        '''),
        _shape('pine', '''
          <ellipse cx="6" cy="1" rx="14" ry="4" fill="#76999f" stroke="none" opacity=".38"/>
          <path d="M0 2v-22" stroke="#724429" stroke-width="4"/>
          <path d="M0-47-8-28l3-1-7 13 5-1-9 13Q-5-1 0-4 9 0 15-4L8-17l4 1-7-13 4 1Z" fill="#285d5d"/>
          <path d="M0-48-8-29l7-6 5 4Z M-4-28-12-17l9-5 3 3 8-2-4-6Q-1-23-4-28Z M-8-16-16-5l9-4 4 3 4-3 7 2-3-6Q-4-9-8-16Z" fill="#eff7f1" stroke="none"/>
        '''),
        _shape('palm', '''
          <path d="M-4 2Q1-26-5-48L-1-50Q6-17 2 2Z" fill="#966842"/>
          <path d="M-2-8h4m-4-6h5m-5-6h5m-5-6h5m-6-6h5m-6-6h5" stroke-width="1"/>
          <path d="M-3-48Q-21-63-28-39Q-21-47-2-46Q-17-44-15-26Q-10-38-2-45Q11-36 10-26Q17-42-1-47Q19-51 25-39Q24-59-1-49Q15-63 20-56Q9-71-4-50Q-15-70-23-58Q-14-61-3-48Z" fill="#3b7261"/>
          <path d="M-25-46Q-18-57-4-49M-1-50Q14-56 22-46M-3-50Q-15-66-21-59M-1-51Q9-66 16-60" fill="none" stroke="#fffdf5" stroke-width="3.5"/>
        '''),
        _shape('lamp', '''
          <ellipse cy="-26" rx="17" ry="18" fill="url(#city-glow)" stroke="none"/>
          <path d="M0 0V-23M-3 0H3" stroke-width="2"/>
          <path d="M-3-23h6l1-8h-8Z" fill="#ffe394"/>
          <path d="M-5-31 0-35 5-31Z" fill="#494342"/>
        '''),
        _shape('light', '''
          <path d="M-27 4q18-16 52-4l9 11-22 5-42-4Z" fill="#a3bdbf"/>
          <path d="M-25 2Q-9-6 0-1L13-6 26 3 9 6-11 5Z" fill="#fffaf0"/>
          <path d="M-14 2 -7-66H7L14 2Q0 7-14 2Z" fill="#fff4ce"/>
          <path d="M3-66H7L14 2 5 4Z" fill="#806f60" opacity=".5" stroke="none"/>
          <path d="M-12-16-11-29Q0-25 11-29L12-16Q0-12-12-16ZM-9-45-8-56H8L9-45Q0-42-9-45Z" fill="#ab3e29" stroke="none"/>
          <path d="M-2 3V-6Q1-12 4-6V4Z" fill="#413832"/>
          <path d="M-11-62-15-68H15L11-62Z" fill="#354b50"/>
          <circle cy="-76" r="40" fill="url(#city-glow)" stroke="none"/>
          <path d="M-10-69V-84H10V-69ZM-4-69V-84M4-69V-84" fill="#ffdb6e"/>
          <path d="M-14-84 0-95 14-84ZM0-94V-101" fill="#b24b30"/>
          <path d="M-17-66V-74H17V-66M-13-66V-74M13-66V-74" stroke-width="1"/>
        '''),
        _shape('ship', '''
          <ellipse cx="4" cy="3" rx="59" ry="10" stroke="none" fill="#387b8f" opacity=".45"/>
          <path d="M-44-5-48-24 5-17 50-22 34-3Q0 7-44-5Z" fill="#714532"/>
          <path d="M-47-17Q5-8 46-16M-46-10Q5 0 40-10" stroke="#e5ac58" stroke-width="2"/>
          <path d="M-50-24Q-5-15 52-22L41-26H-22L-34-30Z" fill="#fff6db"/>
          <path d="M-24-22V-75M9-19V-105M37-20 64-33" stroke="#563d2d" stroke-width="3"/>
          <path d="M-48-24Q-27-44-24-74L9-100Q24-52 59-31M-24-74-6-18M9-100 32-20M-45-23 9-94" stroke-width="1" fill="none"/>
          <path d="M11-87Q29-48 53-33L12-35ZM7-82-22-52 4-50Z" fill="#f8e6c9"/>
          <path d="M-38-61Q-29-45-37-36L-10-32Q-6-48-11-61ZM-6-56Q-1-42-10-32L21-28Q27-41 20-55Z" fill="#f8efd7"/>
          <path d="M-41-61H-8M-12-56H24M-11-80H24" stroke-width="2"/>
          <path d="M-5-80H23L17-74 1-75Z" fill="#e9dec7"/>
          <path d="M-23-75l-23 1 10 4-11 5 23-2ZM9-105l-24-2 7 7-7 3 24 1Z" fill="#ca452b" stroke-width=".9"/>
          <path d="M-60 2h25m19 1h39m8-4h13M-45 9H0" stroke="#e7ffff" stroke-width="3" fill="none"/>
        '''),
        _shape('stall', '''
          <path d="M-24-32V0h49v-32Z" fill="#765138"/>
          <path d="M-22-10h46V0h-46Z" fill="#b9834e"/>
          <path d="M-26-10h53M-24-12h50" stroke="#3d3324"/>
          <path d="M-18-12v10m36-10v10" stroke-width="1"/>
          <circle cx="-7" cy="-16" r="4" fill="#de7329"/>
          <circle cx="0" cy="-17" r="4" fill="#ffc033"/>
          <circle cx="-4" cy="-21" r="4" fill="#fc9c38"/>
          <path d="M-29-25-22-41H22L29-25Q25-19 18-24Q13-19 6-24Q0-19-6-24Q-11-19-18-24Q-25-19-29-25Z"/>
          <path d="M-18-24-14-41H-5L-6-24Q-11-19-18-24ZM6-24 5-41H14L18-24Q13-19 6-24Z" fill="#fff1da"/>
          <path d="M-25-35Q-24-46-15-43Q-7-47 6-42Q23-45 25-35Z" fill="#fffcf1"/>
        '''),
        _shape('column', '''
          <path d="M-17 0v-6h34V0ZM-13-6V-14H13V-6ZM-8-14l2-61H6L8-14Z" fill="#e4c793"/>
          <path d="M1-14V-75H6L8-14Z" fill="#826356"/>
          <path d="M-11-72l-3-7h28l-3 7Z" fill="#936439"/>
          <path d="M-8-79-4-97-1-100-2-108 2-110 6-104 12-109 14-107 8-100 4-99 8-79Z" fill="#355351"/>
          <circle cy="-113" r="4" fill="#466464"/>
          <path d="M8-107 10-118Q8-127 14-124L19-121 23-118 19-113 17-102 17-94 13-99 12-106Z" stroke="#986520" fill="#fbb940"/>
          <path d="M11-116q5-3 6 2M11-110q5-3 6 2" fill="none" stroke="#ffe389"/>
        '''),
        _shape('fair-tree', '''
          <use href="#city-pine" transform="scale(2.7 2.4)"/>
          <path d="M-17-81Q-6-65 17-74M-26-56Q8-47 20-68M-34-26Q-4-9 31-42" stroke-width="3" fill="none" stroke="#eab651"/>
          <path d="M0-130 4-121 15-121 7-114 10-105 0-111-10-105-7-114-15-121-5-121Z" fill="#fff499" stroke="#b97f23"/>
          <g fill="#d94b35" stroke="#fff5c2">
            <circle cx="-7" cy="-89" r="4"/><circle cx="12" cy="-71" r="4"/><circle cx="2" cy="-37" r="5"/>
            <circle cx="-17" cy="-52" r="4"/><circle cx="-22" cy="-22" r="5"/><circle cx="24" cy="-31" r="4"/>
          </g>
        '''),
        _shape('tower', '''
          <path d="M-14-2V-53H14V-2L8 1H-7Z" fill="#cfa880"/>
          <path d="M4 1V-52H14V-3Z" fill="#8f7861"/>
          <path d="M-16-42V-57H-10V-52H-4V-58H4V-52H9V-57H16V-42Z" fill="#dbc5a4"/>
          <path d="M-13-42H13M-13-15H12M-13-5H12M0-36V-24" stroke="#57483a"/>
          <path d="M-14-56H-10M-3-57H3M9-56H14" stroke="#fffced" stroke-width="3"/>
        '''),
        _shape('mountain', '''
          <path d="M-114 7-91-22-76-53-62-46-42-90-32-76 0-145 11-123 22-111 41-72 54-82 77-30 89-37 114 9" fill="#b1c7c9" stroke="#5c7579"/>
          <path d="M-114 7-76-52-62-46-43-90-34-76 0-145-12-66-41-47-63-10-86 4Z" fill="#e6f1eb" stroke="none"/>
          <path d="M0-145-11-65 4-77 6-41 19-62 64-8 47-43 41-72 22-111 11-123Z" fill="url(#city-rake)" stroke="none"/>
          <path d="M-32-79 0-145 12-124 21-112 32-89 16-98 15-90 2-112-6-94-11-98-20-78-20-87Z" fill="#fffcf2" stroke="none"/>
          <path d="M-71-24-43-78-48-53-38-57M31-17 6-56M57-69 53-44 91-4M-95-6-70-38" fill="none" stroke="#668385" stroke-width="2"/>
        '''),
    ))


COAST = ('M-20 878Q105 850 152 812T263 761Q404 735 454 643T570 478'
         'C631 393 684 251 775 182Q844 140 874 145Q906 146 915 205'
         'L963 235 978 270 1059 310 1083 305 1092 321 1218 341'
         'Q1290 337 1342 314L1352 289 1369 290 1380 310Q1534 266 1620 130')


# Поля для подписей. Размеры указаны в пикселях от опорных точек.
_LABEL_BOXES=[
    ('fair',-161,-235,129,-134),('tavern',-128,-177,98,-115),
    ('frozen_pier',14,39,215,136),('sarpi_pass',-138,-130,144,-69),
    ('gonio_fort',-121,74,120,143),('port_town',-127,77,125,150),
    ('chorokhi_bridge',57,-28,260,57),
]


def _spare(points,x,y):
    for key,left,top,right,bottom in _LABEL_BOXES:
        px,py=points[key]
        if left<x-px<right and top<y-py<bottom:
            return False
    return True


def _landscape(rng, points):
    parts = ['<rect width="1600" height="1131" fill="url(#city-sea)" stroke="none"/>']
    # Небольшие волны и льдины по обеим сторонам мыса.
    waves=[]
    for _ in range(800):
        x,y=rng.randint(12,1590),rng.randint(12,865)
        if (x<900 and x+y*.9>895) or (x>=900 and y>319):
            continue
        if rng.random()<.10:
            size=rng.choice([.33,.49,.8,.98])
            parts.append(f'<path transform="translate({x} {y}) scale({size})" d="M-20 0 -11-7 12-6 24 0 8 6-7 7Z" fill="#d9e6e2" stroke="#6a989e"/>')
        else:
            waves.append(f'M{x} {y}q6 4 12 0q6 4 12 0')
    parts.append(f'<path d="{"".join(waves)}" fill="none" stroke="#fefdf6" opacity=".32"/>')
    for width, color, opacity in [(110,'#ccf3ed',.15),(72,'#d7f0e9',.19),(34,'#d5e9e4',.58),(12,'#f6fcf0',.96)]:
        parts.append(f'<path d="{COAST}" fill="none" stroke="{color}" stroke-width="{width}" opacity="{opacity}"/>')
    parts.append(f'<path d="{COAST}V1150H-20Z" fill="url(#city-land)" stroke="#625444" stroke-width="3"/>')
    for x,y in [(1070,140),(1382,60),(686,100),(95,284),(394,516),(1520,134)]:
        parts.append(f'<path transform="translate({x} {y})" d="M-11-4Q-5-5 0 2 7-7 13-6 M18 8q4-1 8 3q3-6 8-6" fill="none" stroke="#365963" stroke-width="2"/>')
    # Устье реки и тихие заводи.
    x,y=points['chorokhi_bridge']
    river=f'M380 680Q454 668 512 719L{x} {y}Q724 890 818 861T1046 946Q1090 975 1200 1028'
    for width,color in ((79,'#b8b8a7'),(76,'#fafff5'),(64,'#699298'),(60,'#94bec1')):
        parts.append(f'<path stroke="{color}" stroke-width="{width}" stroke-linecap="butt" fill="none" d="{river}"/>')
    parts.append('<path d="M379 649Q346 649 293 659L339 696 343 713 384 710Z" fill="#94bec1" stroke="none"/>')
    parts.append('<path d="M284 675h41m-7 18h41m-10-24h21m-92 30h19" stroke="#e5fafa" stroke-width="2"/>')
    parts.append('<path d="M310 675l25-13 11 4 18 1-9 9-21 1ZM308 703l8-3 5 4-7 3Z" fill="#e7eee5" stroke="#89b6bb"/>')
    parts.append(f'<path stroke="#e3f9f7" stroke-width="2" stroke-dasharray="78 20 36 12 56 81" fill="none" d="{river}"/>')
    # Снежный хребет и лесистые склоны.
    for row in range(3):
        for j in range(5):
            x,y=1610-183*j+row*70,475+j*155+row*207
            parts.append(_use('mountain', x,y,rng.choice((1.55,1.73,1.9))))
    for x,y in [(1460,1050),(1290,980),(1370,734),(1490,620),(1530,492),(1030,1075),(880,778),(977,783),(310,1070),(525,1045),(703,985),(240,893),(645,688),(1174,853),(1472,889),(1246,771),(1310,904),(1180,940),(827,1070),(856,970),(399,790),(263,827),(485,815)]:
        for xx,yy in sorted([(x+rng.randint(-82,82),y+rng.randint(-37,45)) for _ in range(23)],key=lambda pt:pt[1]):
            if not _spare(points,xx,yy-20) or any(math.hypot(xx-a,yy-b)<58 for a,b in points['road']):
                continue
            parts.append(_use('pine',xx,yy,rng.choice((.56,.77,1,1.28))))
    for x,y,s in [(2,980,.85),(59,979,.55),(134,973,.35),(186,1175,.66),(265,1140,1),(28,1085,.89)]:
        parts.append(_use('mountain',x,y,s))
    return ''.join(parts)


def _neighborhoods(rng, points):
    # Сетка улиц расходится от берега и поворачивает к гавани.
    parts=[]
    streets=[
        'M680 564 800 429 865 253 895 190',
        'M628 478 791 561 1024 697 1290 622 1459 495 1510 290',
        'M694 330 888 349 963 391 1126 429 1292 565 1420 352',
        'M750 233 931 313 1070 416 1102 622 1086 739',
        'M719 670 943 557 1108 644 1424 423',
        'M891 747 908 584 934 420',
        'M1030 730 1261 505 1275 345',
        'M715 430 947 661 989 742',
        'M766 631 820 744',
        'M1368 330 1476 380 1587 230',
        'M1327 517 1536 362'
    ]
    for d in streets:
        for w,c in ((12,'#d1c0a7'),(10,'#fff8e5')):
            parts.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"/>')
    # Цвет дома, точка нижнего этажа и относительный размер квартала.
    walls=['#cf9a64','#d28a64','#c9a37a','#dcb977','#f4c486','#bc795b','#ccbea2']
    blocks=[(796,225,4,.58),(770,275,6,.61),(726,315,4,.60),(804,357,2,.69),
            (681,387,3,.66),(638,441,3,.65),(636,491,2,.50),
            (707,483,4,.74),(747,435,2,.66),(749,516,2,.51),
            (954,311,3,.7),(1038,359,2,.59),(1090,368,3,.7),
            (1050,428,2,.57),(985,604,5,.78),(937,654,3,.66),
            (919,714,4,.68),(847,663,2,.55),(800,725,3,.61),
            (756,660,3,.61),(789,608,5,.72),(1099,555,4,.76),
            (1140,607,4,.73),(1021,699,4,.66),(1091,716,3,.67),
            (1216,407,3,.60),(1254,522,5,.78),(1320,475,3,.66),
            (1324,549,3,.61),(1282,595,2,.75),(1372,363,6,.66),
            (1390,418,4,.77),(1475,321,4,.69),(1506,266,2,.74)]
    items=[]
    for x,y,count,s in blocks:
        for j in range(count):
            kind=rng.choice(['villa','villa','block','pine'])
            items.append((x+(j*51*s), y+rng.randint(-6,6), kind, round(s*rng.uniform(.89,1.17),2)))
    road=points.get('road',[])
    for x,y,kind,s in sorted(items,key=lambda item:item[1]):
        if not _spare(points,x,y-11) or any(math.hypot(x-a,y-13-b)<50 for a,b in road):
            continue
        parts.append(_use(kind,x,y,s,rng.choice((-3,-1,0,1,3)),rng.choice(walls)))
    for x,y,step_x,step_y in [(622,526,28,-36),(723,477,25,-31),(785,406,14,-27),(1395,514,43,-27),(1204,663,39,-21)]:
        for j in range(3):
            parts.append(_use('palm',x+step_x*j,y+step_y*j,.84))
    return ''.join(parts)


def _features(p):
    parts=[]
    x,y=p['lighthouse']
    parts.append(_use('light',x,y))
    x,y=p['frozen_pier']
    parts.append(f'''<g transform="translate({x} {y})" stroke="#588994">
      <path d="M-235-60-181-83-130-64-74-92 13-99 42-125 175-99 166-70 208-43 167-3 86 25 0 17-92 41-164 35-193-13-226-27Z" fill="#d0e1df"/>
      <path d="M-225-57-174-74-142-60-186-29-218-32Z M-182-25-95-48-111 8-163 26Z M-98-32 -60-49-7-34 9-12-82 30-104 14Z M24-51 81-36 49 1 1 6 13-22Z M61 1 102-47 137-40 161-12 108 10Z M139-53 164-68 191-47 167-22Z" fill="#eef6ee" stroke="none"/>
      <path d="M-165-61-181-25-165-10M-178-24l-28-12M-90-38-117-17-106-4-127 16M-104-2l30-3M19-12l20-25 24-1M39-37l-5-13M130-34l16-9 10 8-12 15 30-7" fill="none" stroke="#85aeb9"/>
      </g>''')
    for shift in (-79, -27, 45):
        end = y + (68 if shift<0 else 46)
        parts.append(f'<path d="M{x+shift} {end}V{y-48}" stroke="#614731" stroke-width="12"/><path d="M{x+shift} {end}V{y-48}" stroke="#ebca95" stroke-width="9" stroke-dasharray="4 1"/>')
    for xx,yy,sz in [(-138,-40,.84),(-19,-60,1.3),(112,-63,1)]:
        parts.append(_use('ship',x+xx,y+yy,sz))
    x,y=p['fair']
    parts.append(f'<ellipse cx="{x}" cy="{y-8}" rx="109" ry="59" fill="#f9eccb" stroke="#b59762" stroke-width="2"/>')
    for xx,yy in [(-68,-21),(-51,7),(51,4),(78,9)]:
        parts.append(_use('lamp',x+xx,y+yy))
    parts.extend([_use('column',x-27,y-15,1.16),_use('fair-tree',x+28,y-11,1.05)])
    for j,(xx,yy) in enumerate([(-86,-32),(86,-38),(-67,15),(-24,36),(21,33),(67,18)]):
        parts.append(_use('stall',x+xx,y+yy,.71,0,['#c04b35','#2d6863'][j%2]))
    x,y=p['port_town']
    parts.extend([_use('block',x,y,1.26,0,'#dfad64'),_use('villa',x+56,y,.92,0,'#d88c6a')])
    x,y=p['tavern']
    parts.extend([_use('block',x-4,y,1.48,0,'#e49451'),_use('villa',x+43,y+3,1.15,0,'#c45f37'),_use('lamp',x-58,y)])
    x,y=p['gonio_fort']
    parts.append(f'''<g transform="translate({x} {y})">
      <path d="M-61-22 5-68 69-37 71 3 3 32-61 7Z" fill="#b39b78"/>
      <path d="M-61-22 5-68 69-37 2-5Z" fill="#fdf3dd"/>
      <path d="M-60-27 3-3 69-35V3L3 31-60 8Z" fill="#c49f75"/>
      <path d="M3-3 69-35V3L3 31Z" fill="url(#city-rake)"/>
      <path d="M-39 15V0Q-27-22-15 7V24Z" fill="#433c37"/>
      <path d="M-60-27 3-3 69-35" fill="none" stroke="#fffefa" stroke-width="6"/>
      {_use('tower',-60,11)}{_use('tower',66,3)}{_use('tower',4,32)}{_use('tower',4,-62,.8)}
      <path d="M-42 14V-8Q-31-32-18-1V24Z" fill="#513f35" stroke="#806049" stroke-width="3"/>
      <path d="M-38 10V-7Q-31-20-22-1V17L-38 10Z" fill="#312820" stroke="none"/>
      <path d="M-40-2l20 8M-36-10V5M-30-9V5M-24-7V7" stroke="#ad8b5b" stroke-width="1.5"/>
      <path d="M-41 14-21 21-36 37-60 32Z" fill="#e0c596" stroke="none"/>
      <path d="M4-103V-136M65-52V-86" stroke-width="2.5"/>
      <path d="M4-134Q18-139 39-128L25-125 34-117Q20-123 4-118ZM65-86 94-81 82-76 88-69 65-72Z" fill="#a83227"/>
      <path d="M14-126h8m-4-4v8M72-78h7" stroke="#f6ca75" stroke-width="2"/>
      </g>''')
    x,y=p['chorokhi_bridge']
    parts.append(f'''<g transform="translate({x} {y}) rotate(-50)">
      <path d="M-62-19H62V19H-62Z" fill="#b68d67"/>
      <path d="M-60-17H58M-60 16H58" fill="none" stroke="#fff9ed" stroke-width="5"/>
      <path d="M-60-13H60M-60 12H60" fill="none"/>
      {_use('lamp',-50,18,.88,50)}{_use('lamp',49,-16,.88,50)}
      </g>''')
    return ''.join(parts)


def _vignettes(p):
    """Сценки на ярмарке и у трактира."""
    x,y=p['tavern']
    tavern=f'''<g transform="translate({x} {y})">
      <path d="M-35-33H5L11-24H-41Z" fill="#b44c2a"/>
      <path d="M-31-33l-5 9m15-9-3 9m17-9v9M1-33l4 9" stroke="#ffeda6" stroke-width="3"/>
      <path d="M18-35h29m-4 0v8M23-30h20V-8H23Z" fill="#3b5559" stroke="#423627" stroke-width="2"/>
      <path d="M33-26v14m-6-6q6 11 12 0m-10-4h8" stroke="#f5d179" stroke-width="2.5"/>
      </g>'''
    x,y=p['fair']
    fair=f'''<g transform="translate({x} {y})">
      <path d="M-126-21Q-74-84-28-66M4-49Q51-100 106-58" stroke="#634e33" stroke-width="1.4" />
      <path d="M-126-21Q-74-84-28-66M4-49Q51-100 106-58" stroke="#fbb62c" stroke-dasharray=".1 10" stroke-width="5"/>
      <path d="M-7 0l-5 20H4L0 1M8-4 4 13H19L14-5" fill="#af492c"/>
      <circle cx="-5" cy="-2" r="5" fill="#8f552d"/><circle cx="11" cy="-5" r="6" fill="#42555c"/>
      </g>'''
    return tavern+fair


def render(points):
    rng=random.Random(317)
    return (f'<defs>{_definitions()}</defs>'
            '<g id="city-illustration" fill="none" stroke="#463b32" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">'
            + _landscape(rng,points) + _neighborhoods(rng,points) + _features(points)
            + _vignettes(points) + '</g>')
