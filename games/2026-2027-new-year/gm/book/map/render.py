"""Собирает карты ярмарки и города. Рисунки одинаковые для игроков и Мастеров."""
from html import escape
import json
from math import dist
from pathlib import Path
import runpy
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]


def document(title, artwork, forbidden=()):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           'width="1600" height="1131" viewBox="0 0 1600 1131" role="img">'
           f'<title>{escape(title)}</title>{artwork}</svg>')
    root = ElementTree.fromstring(svg)
    ids = [e.get('id') for e in root.iter() if e.get('id')]
    if len(ids) != len(set(ids)):
        raise ValueError('Повторяется идентификатор SVG на карте ' + title)
    raw = svg.casefold()
    for word in ('отморозк', 'караван', 'молчун', 'засад', 'главарь', *forbidden):
        if word in raw:
            raise ValueError(f'Проверьте карту «{title}». Найдено «{word}»')
    return svg


def fair_map(frame):
    plan = json.loads((HERE / 'fair.json').read_text(encoding='utf-8'))
    points = {key: tuple(p['xy']) for key, p in plan['places'].items()}
    points.update({key: tuple(xy) for key, xy in plan['decor'].items()})
    road = [tuple(pt) for pt in plan['road']]
    if not all(0 <= x <= 1600 and 0 <= y <= 1131 for x, y in points.values()):
        raise ValueError('Точка за пределами ярмарки')
    base = runpy.run_path(str(HERE / 'fair.py'))['render'](points, road)
    base += runpy.run_path(str(HERE / 'stalls.py'))['render'](points)
    annotate = runpy.run_path(str(HERE / 'fair_labels.py'))['render']
    result = dict(title=plan['title'], places=[dict(id=k, **v) for k, v in plan['places'].items()])
    # Ярмарка одна для всех, поэтому на ней не должно быть подсказок.
    result['players'] = document(plan['title'], base + annotate(plan) + frame(),
                                 ('илья', 'слежк', 'расписка', 'побег', 'лишний бюст', 'крючья гавань'))
    return result


def minutes(value):
    h, m = map(int, value.split(':'))
    if not (0 <= h < 24 and 0 <= m < 60):
        raise ValueError('Проверьте время на часах ' + value)
    return h * 60 + m


def atlas():
    start = json.loads((HERE.parent / 'opening.json').read_text(encoding='utf-8'))[0]['gameTime']
    plan = json.loads((HERE / 'plan.json').read_text(encoding='utf-8'))
    points = {key: tuple(p['xy']) for key, p in plan['places'].items()}
    names = {key: p['name'] for key, p in plan['places'].items()}
    places = [dict(id=key, **p) for key, p in plan['places'].items()]
    road, anchors = [], {}
    for point in plan['road']:
        if isinstance(point[0], str):
            key, dx, dy = point
            x, y = points[key]
            road.append((x + dx, y + dy))
            anchors[key] = len(road) - 1
        else:
            road.append(tuple(point))
    if list(anchors) != [s['pin'] for s in plan['caravan']]:
        raise ValueError('Порядок точек каравана должен совпадать с Санным трактом')
    if not all(0 <= x <= 1600 and 0 <= y <= 1131 for x, y in [*points.values(), *road]):
        raise ValueError('Точка за пределами карты Черноморозья')
    stops, times, timeline = [], {}, []
    last = -1
    for stop in plan['caravan']:
        key = stop['pin']
        arrival = minutes(stop['time'])
        if arrival <= last or key in times:
            raise ValueError('Проверьте время и порядок движения каравана у ' + names[key])
        if timeline:
            segment = road[from_index:anchors[key]+1]
            length = sum(dist(a, b) for a, b in zip(segment, segment[1:]))
            covered = 0
            for a, b in zip(segment, segment[1:]):
                covered += dist(a, b)
                if b != segment[-1]:
                    timeline.append(dict(xy=b, minute=last + (arrival-last)*covered/length))
        from_index = anchors[key]
        timeline.append(dict(xy=road[from_index], minute=arrival, name=names[key]))
        last = arrival
        times[key] = stop['time']
        if 'sled' in stop:
            if min(stop['sled'], stop['walk']) < 0:
                raise ValueError('Проверьте время в пути до ' + names[key])
            stops.append(dict(stop, name=names[key], arrival=arrival))

    base = runpy.run_path(str(HERE / 'city.py'))['render'](dict(points, road=road))
    lettering = runpy.run_path(str(HERE / 'lettering.py'))
    title = names['port_town'] + ' и окрестности'
    departure = minutes(plan['departure'])
    if not minutes(start) <= departure <= timeline[0]['minute']:
        raise ValueError('Проверьте время выхода с причала')
    result = dict(places=places, stops=stops, times=times, title=title, timeline=timeline,
                  departure=departure, departureText=plan['departure'],
                  fair=fair_map(lettering['_frame']))
    # Карта одна для всех, без времени и пути каравана. Сани добавляются только на экране Мастеров.
    result['players'] = document(title, base + lettering['render'](points, names, road), times.values())
    x, y = timeline[0]['xy']
    sleigh = (HERE / 'sleigh.svg').read_text(encoding='utf-8')
    result['sleighMark'] = f'<g id="ink-sleigh" transform="translate({x} {y})">{sleigh}</g>'
    return result


def export_maps(maps):
    for mode in ('players', 'gm'):
        target = GAME / 'dist' / mode / f'chernomorozye-{mode}.svg'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(maps['players'], encoding='utf-8')
        target.with_name(f'fair-{mode}.svg').write_text(maps['fair']['players'], encoding='utf-8')


if __name__ == '__main__':
    export_maps(atlas())
