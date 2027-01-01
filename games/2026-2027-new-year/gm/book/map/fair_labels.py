"""Вывески ярмарки. Названия и отступы задаются в fair.json."""
from html import escape

INK, CREAM, GOLD, RUBY = '#143d43', '#fff1d3', '#ba8138', '#9d3325'
SERIF = "Georgia, 'Times New Roman', serif"


def label(x, y, name, size=24, color=INK, *, spacing=0, halo=0, style='normal', weight=700):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" '
            f'font-family="{SERIF}" font-style="{style}" font-weight="{weight}" '
            f'fill="{color}" letter-spacing="{spacing}" stroke="{CREAM}" '
            f'stroke-width="{halo}" stroke-linejoin="round" paint-order="stroke fill">'
            f'{escape(name)}</text>')


def badge(title, subtitle):
    return f'''<g transform="translate(48 48)">
      <path d="M0 22Q22 22 22 0H464Q464 22 486 22V121Q464 121 464 143H22Q22 121 0 121Z"
            fill="{INK}" stroke="{CREAM}" stroke-width="6"/>
      <path d="M7 28Q28 25 28 7H458Q461 25 479 28V115Q459 118 458 136H28Q27 118 7 115Z"
            stroke="#e2b464" stroke-width="2" fill="none"/>
      <path d="M50 36H207 M279 36H436 M241 17V55 M224 36H258 M230 25L252 47 M252 25L230 47"
            fill="none" stroke="#eac480" stroke-width="1.6"/>
      <path d="M241 22L245 32L255 36L245 40L241 50L237 40L227 36L237 32Z" fill="#ffdb91"/>
      {label(243,85,title,47,CREAM)}
      {label(243,117,subtitle.upper(),17,'#ffd28a',spacing=3)}
    </g>'''


def render(data):
    parts = [badge(data['title'], data['subtitle'])]
    for key, point in data['places'].items():
        x, y = (a+b for a,b in zip(point['xy'], point['label']))
        parts.append(label(x, y, point['name'], 26, RUBY if key == 'stage' else INK, halo=8))
    parts.append('<g transform="translate(778 764) rotate(3)">'
                 + label(0,0,'Санный тракт',23,'#65391d',halo=6,style='italic',spacing=1.3)
                 + '</g>')
    return ''.join(parts)
