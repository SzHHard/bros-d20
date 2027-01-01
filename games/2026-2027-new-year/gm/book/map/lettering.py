"""Подписи, орнамент и дорога на карте Черноморозья. Карта одна для всех.

Геометрия тракта общая с книгой. Для сдвига подписи
достаточно поменять смещения в LABELS. Они заданы от точки на карте.
"""
from html import escape

PAPER = '#fff1ce'
INK = '#153842'
GOLD = '#b68136'
RED = '#ac241b'
SERIF = "Georgia, 'Times New Roman', serif"


def _text(x, y, label, size, *, color=INK, font=SERIF, weight=700, spacing=0,
          halo=0, style='normal', anchor='middle'):
    outline = (f' stroke="{PAPER}" stroke-width="{halo}" stroke-linejoin="round" '
               'paint-order="stroke fill"') if halo else ''
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" '
            f'font-size="{size}" font-weight="{weight}" font-style="{style}" '
            f'fill="{color}" letter-spacing="{spacing}"{outline}>{escape(label)}</text>')


def _star(x, y, r, color=GOLD):
    return (f'<path transform="translate({x} {y}) scale({r / 10})" fill="{color}" '
            'd="M0 -12 L2 -3 8 -8 3 -2 11 0 3 2 8 8 2 3 0 12 -2 3 -8 8 -3 2 -11 0 -3 -2 -8 -8 -2 -3Z"/>')


def _frame():
    frame = [
        f'<rect x="7" y="7" width="1586" height="1117" fill="none" stroke="{INK}" stroke-width="14"/>',
        '<rect x="8" y="8" width="1584" height="1115" fill="none" stroke="#d9b574" stroke-width="2"/>',
        f'<rect x="17" y="17" width="1566" height="1097" fill="none" stroke="{PAPER}" stroke-width="7"/>',
        f'<rect x="21" y="21" width="1558" height="1089" fill="none" stroke="{INK}" stroke-width="2"/>',
        f'<rect x="25" y="25" width="1550" height="1081" fill="none" stroke="{GOLD}" stroke-width="1"/>',
    ]
    for x, y, angle in ((0, 0, 0), (1600, 0, 90), (1600, 1131, 180), (0, 1131, 270)):
        frame.append(f'<g transform="translate({x} {y}) rotate({angle})">')
        frame.append(f'<path fill="{INK}" d="M0 0H98V15Q37 15 37 37Q15 37 15 98H0Z"/>')
        frame.append('<path fill="none" stroke="#d9b574" stroke-width="2" d="M105 8H8V105M82 17H17V82"/>')
        frame.append(f'<circle cx="26" cy="26" r="18" fill="{INK}" stroke="#dfbb76" stroke-width="2"/>')
        frame.append(_star(26, 26, 12, '#f5d692'))
        frame.append('</g>')
    return ''.join(frame)


def _cartouche(name):
    # Маленькая морская звезда и загнутые края рамки над полем моря.
    return f'''
    <g transform="translate(52 52)">
      <path d="M23 4H484Q484 26 506 26V126Q484 126 484 148H23Q23 126 1 126V26Q23 26 23 4Z"
            transform="translate(2 5)" fill="{INK}" opacity=".24"/>
      <path d="M23 4H484Q484 26 506 26V126Q484 126 484 148H23Q23 126 1 126V26Q23 26 23 4Z"
            stroke="{INK}" stroke-width="3" fill="{PAPER}"/>
      <path d="M29 10H478Q477 30 500 32V120Q478 120 478 142H29Q29 120 7 120V32Q29 30 29 10Z"
            stroke="{GOLD}" stroke-width="1.4" fill="none"/>
      <path d="M44 31H228 M278 31H462 M45 117H113 M394 117H462"
            stroke="{GOLD}" stroke-width="1.4"/>
      {_star(253, 31, 14, RED)}
      {_star(229, 31, 4)}{_star(277, 31, 4)}
      {_text(253, 86, name, min(54, 660 // max(1, len(name))), spacing=.4)}
      {_text(254, 123, 'И ОКРЕСТНОСТИ', 18, spacing=4.1, color='#774623')}
    </g>'''


def _compass(x, y):
    parts = [f'<g transform="translate({x} {y})">',
             f'<circle r="55" fill="{PAPER}" opacity=".65"/>',
             f'<circle r="56" fill="none" stroke="{INK}" stroke-width="1.6"/>',
             f'<circle r="49" fill="none" stroke="{GOLD}" stroke-width="1.6"/>']
    for i in range(32):
        parts.append(f'<path d="M0 -56V-50" transform="rotate({i*11.25})" stroke="{INK}" stroke-width="1.2"/>')
    for i in (1, 3, 5, 7, 0, 2, 4, 6):
        r, w = (46, 7) if i % 2 else (76, 12)
        color = RED if i == 0 else (GOLD if i % 2 else INK)
        parts.append(f'<g transform="rotate({i*45})"><path d="M0 -{r} L{w} 0H-{w}Z" '
                     f'stroke="{INK}" fill="{PAPER}"/><path d="M0 -{r} L{w} 0H0Z" fill="{color}"/></g>')
    parts.append(f'<circle r="9" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/><circle r="4" fill="{PAPER}"/>')
    for xx, yy, label in [(0, -83, 'С'), (90, 7, 'В'), (0, 101, 'Ю'), (-90, 7, 'З')]:
        parts.append(_text(xx, yy, label, 21, halo=3))
    parts.append('</g>')
    return ''.join(parts)


def _path(coords):
    # Кривая проходит через опорные точки.
    def xy(p):
        return f'{p[0]:g} {p[1]:g}'

    d = ['M' + xy(coords[0])]
    for i, (a, b) in enumerate(zip(coords, coords[1:])):
        p = coords[i - 1] if i else a
        q = coords[i + 2] if i + 2 < len(coords) else b
        c = [a[j] + (b[j] - p[j]) / 6 for j in (0, 1)]
        e = [b[j] - (q[j] - a[j]) / 6 for j in (0, 1)]
        d.append(f'C{xy(c)} {xy(e)} {xy(b)}')
    return ''.join(d)


def _road(coords):
    d = _path(coords)
    layers = [(21, '#77492b'), (18, '#ffe9b7'), (13, '#ce9a59'), (11, '#ffe5ae')]
    out = [f'<g fill="none" stroke-linejoin="round" stroke-linecap="round">']
    for width, color in layers:
        out.append(f'<path d="{d}" stroke="{color}" stroke-width="{width}"/>')
    out.append('</g>')
    return ''.join(out)


# Отступы от точки и размер подписи.
LABELS = {
    'sarpi_pass':        (13, -105, 25),
    'gonio_fort':        (8, 105, 25),
    'chorokhi_bridge':   (161, 10, 26),
    'fair':              (-19, -186, 29),
    'port_town':         (0, 98, 26),
    'tavern':            (-16, -149, 21),
    'frozen_pier':       (113, 63, 24),
    'lighthouse':        (-125, -72, 23),
}


def _label(key, point, name):
    dx, dy, size = LABELS.get(key, (0, -55, 24))
    x, y = point[0]+dx, point[1]+dy
    color = '#8b261d' if key in ('port_town', 'fair') else INK
    result = []
    if key == 'frozen_pier':
        result.append(f'<ellipse cx="{x}" cy="{y+12}" rx="124" ry="39" fill="url(#ink-port-wash)"/>')
    if key == 'tavern':
        start, end = y+10, point[1]-102
        result.append(f'<path d="M{x} {start}V{end}" stroke="{INK}" stroke-width="1.4"/>'
                      f'<circle cx="{x}" cy="{end}" r="3" fill="{INK}" stroke="{PAPER}"/>')
    result.append(_text(x, y, name, size, color=color, halo=8))
    if key == 'frozen_pier':
        result.append(_text(x, y+24, 'Вмёрзший Причал', 19, style='italic', halo=6))
    return ''.join(result)


def _key():
    # Нижняя кромка карты, за городом.
    return f'''
    <g transform="translate(1160 1020)">
      <path d="M0 0H390V62H0Z" stroke="{INK}" stroke-width="2" fill="{PAPER}"/>
      <rect x="5" y="5" width="380" height="52" stroke="{GOLD}" fill="none"/>
      <path d="M26 31H112" stroke="#77492b" stroke-width="14"/>
      <path d="M26 31H112" stroke="#ffe5ae" stroke-width="11"/>
      {_text(136, 38, 'Санный тракт', 21, anchor='start')}
      {_star(357, 31, 11)}
    </g>'''


def render(points, names, road):
    """Подписи и дорога. Карта одна для всех, поэтому на ней только география."""
    definitions = f'''<defs>
      <radialGradient id="ink-port-wash">
        <stop offset=".75" stop-color="{PAPER}" stop-opacity=".93"/>
        <stop offset="1" stop-color="{PAPER}" stop-opacity="0"/>
      </radialGradient></defs>'''
    out = ['<g id="ink-atlas">', definitions, _road(road), _cartouche(names['port_town']), _compass(190, 475)]
    for key, point in points.items():
        out.append(_label(key, point, names[key]))
    out.append('<g transform="translate(629 706) rotate(-60)">'
               + _text(0, 0, 'Санный тракт', 23, color='#6d3b17', style='italic', halo=7, spacing=1.2) + '</g>')
    out.extend([_key(), _frame(), '</g>'])
    return ''.join(out)
