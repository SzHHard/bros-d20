"""Собрать автономную книгу Мастера и проверенный движок листов в один HTML."""
import argparse
import base64
from html import escape
import json
from pathlib import Path
import re
import runpy

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[1]
MAP = HERE / 'map'
PARTY_MINUTES = 120
# Листы со статами, но пока без приёмов, истории FYI и вопросов в сценах.
IN_PROGRESS = set()
# У этих героев истории FYI убрали. Вступления на листе достаточно.
WITHOUT_STORY = {'archie', 'batyr', 'sashasana', 'bayun', 'minimax'}


def read(path):
    return path.read_text(encoding='utf-8')


def data(name):
    return json.loads(read(HERE / (name + '.json')))


def file_stem(title):
    letters = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
    latin = 'a b v g d e yo zh z i y k l m n o p r s t u f kh ts ch sh shch - y - e yu ya'
    name = title.lower().replace('ье', 'ye').translate(str.maketrans(dict(zip(letters, latin.split()))))
    return re.sub('[^a-z0-9]+', '-', name).strip('-') or 'new-year'


def script_value(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')


def image(name):
    asset = GAME / 'assets/visual' / (name + '.webp')
    return 'data:image/webp;base64,' + base64.b64encode(asset.read_bytes()).decode()


def first_sleigh():
    # Один и тот же текст для сценария, просмотра в книге и печати.
    source = read(GAME / 'plot/01-first-sleigh.md').strip()
    preface, *blocks = source.split('\n### ')
    title, _, intro = preface.strip().split('\n\n', 2)
    positions = []
    for block in blocks:
        heading, *lines = block.strip().split('\n\n')
        positions.append(dict(heading=heading, lines=lines))
    if len(positions) != 6 or any(not entry['lines'] for entry in positions):
        raise ValueError('Проверьте шесть описаний в 01-first-sleigh.md')
    return dict(title=title.removeprefix('# '), intro=intro, positions=positions,
                picture=image('first-sleigh'))


def replace_once(html, target, replacement):
    if html.count(target) != 1:
        raise ValueError('Изменился шаблон листов, проверьте вставку ' + target[:70])
    return html.replace(target, replacement, 1)


def build(sync_portraits=False):
    title = read(HERE / 'title.txt').strip()
    if not title or '\n' in title:
        raise ValueError('В title.txt нужна одна строка с названием игры')
    label = escape(title)
    source = GAME / 'characters/pcs/index.html'
    sheets = read(source)
    # Синхронизируем заголовки отдельного листа, не трогая его редактор и сохранения.
    for left, right in [('<title>Отряд героев — Новогодняя игра 2026–2027 · ', '</title>'),
                        ('<div class="eyebrow">', ' · 2026–2027<a class="game-entry')]:
        start = sheets.index(left) + len(left)
        sheets = sheets[:start] + label + sheets[sheets.index(right, start):]
    # В листах и сценарии показываем ту же сноску, которую можно отправить игрокам.
    note = read(GAME / 'handouts/public/maximinus-fyi.html')
    left, right = '<!-- fyi-start -->', '<!-- fyi-end -->'
    content = note.split(left)[1].split(right)[0]
    sheets = replace_once(sheets, left + sheets.split(left)[1].split(right)[0] + right,
                          left + content + right)
    start, end = '/* __CHARACTERS_DATA_START__ */', '/* __CHARACTERS_DATA_END__ */'
    raw = sheets.split(start)[1].split(end)[0].split('=', 1)[1].strip().rstrip(';')
    original = json.loads(raw)
    heroes = data('heroes')
    if [p['id'] for p in heroes] != [p['id'] for p in original]:
        raise ValueError('Проверьте состав отряда')
    for hero in heroes:
        if hero['id'] in IN_PROGRESS | WITHOUT_STORY:
            continue
        if sheets.count(f'<article id="{hero["id"]}Note"') != 1:
            raise ValueError('Проверьте историю FYI для ' + hero['id'])
    if sync_portraits:
        # Обновляем рисунки в автономных карточках только по явному флагу.
        portraits = data('portraits')
        for card in original:
            card['portrait'] = image('portraits/' + portraits[card['id']])
        updated = json.dumps(original, ensure_ascii=False, indent=2).replace('<', r'\u003c')
        sheets = replace_once(sheets, raw, updated)
        raw = updated
    for h, card in zip(heroes, original):
        # Один портрет на две версии листа, без дубля в данных концепта.
        if not h['portrait']:
            h['portrait'] = card.pop('portrait', '')
        if h['status'] == 'ready' and not (h['secret'].strip() and h['name'].strip()):
            raise ValueError('Готовому герою нужны имя и секрет — ' + h['id'])
        if (not h['abilities'] and h['id'] not in IN_PROGRESS) or not all(isinstance(v, int) for v in h['stats'].values()):
            raise ValueError('Проверьте лист ' + h['id'])
        if h['stats'] != card['stats']:
            raise ValueError('Характеристики в листе и книге расходятся у героя ' + h['id'])
    totals = {h['id']: sum(h['stats'].values()) for h in heroes}
    if len(set(totals.values())) > 1:
        raise ValueError('Суммы характеристик должны совпадать. ' +
                         ', '.join(f'{key} {value:+d}' for key, value in totals.items()))
    story = data('opening') + data('road')
    if any(not s.get('pace') or not s.get('story') or s['minutes'] <= 0 for s in story):
        raise ValueError('В каждой сцене нужны длительность, подсказка по темпу и «Что происходит»')
    if sum(s['minutes'] for s in story) > PARTY_MINUTES:
        raise ValueError('План партии выходит за пределы двух часов')
    prompts = data('spotlights')
    if [p['scene'] for p in prompts] != [s['title'] for s in story]:
        raise ValueError('Проверьте порядок сцен в подсказках Мастерам')
    speakers = {h['id'] for h in heroes} - IN_PROGRESS
    for scene, prompt in zip(story, prompts):
        if set(prompt['questions']) != speakers or not all(prompt['questions'].values()):
            raise ValueError('Проверьте вопросы героям в сцене «' + scene['title'] + '»')
        if not prompt['oracle'].get('print'):
            raise ValueError('Проверьте ответы Оракула в сцене «' + scene['title'] + '»')
        scene['questions'] = prompt['questions']
        scene['oracle'] = prompt['oracle']
    renderer = runpy.run_path(str(MAP / 'render.py'))
    maps = renderer['atlas']()
    places = {p['id']: p['name'] for p in maps['places']}
    # У каждого значка есть связанная с ним сцена, даже после перестановки прилавков.
    fair_pins = {item['pin'] for scene in story if scene.get('area') == 'fair'
                 for item in scene['beats'] + scene.get('stalls', []) if 'pin' in item}
    if fair_pins != {p['id'] for p in maps['fair']['places']}:
        raise ValueError('Проверьте соответствие мест ярмарки и подсказок в opening.json')
    def place_names(value):
        # Реплики и карта берут время проезда из одной таблицы.
        value = re.sub(r'@@at:([a-z_]+)@@', lambda m: maps['times'][m[1]], value)
        return re.sub(r'@@place:([a-z_]+)@@', lambda m: places[m[1]], value)

    for scene in story:
        for key in {'location', 'master', 'read'} & scene.keys():
            scene[key] = place_names(scene[key])
        npc = scene.get('npc')
        if npc and npc.get('portrait'):
            npc['portrait'] = image('portraits/' + npc['portrait'])
        for part in [*scene['beats'], *scene.get('chase', {}).values()]:
            part['text'] = place_names(part['text'])
        assert scene['pin'] in places, scene['title']
    book = read(HERE / 'book.html').replace('@@cover@@', image('winter-harbor'))
    book = book.replace('@@map_title@@', escape(maps['fair']['title']))
    book = book.replace('@@faces@@', image('winter-faces')).replace('@@title@@', label)
    guests = json.loads(read(GAME / 'characters/npcs/last-guests.json'))
    if len({guest['id'] for guest in guests}) != len(guests):
        raise ValueError('Повторяется ключ в списке Последних гостей')
    for guest in guests:
        if guest.get('portrait'):
            guest['portrait'] = image('guests/' + guest['portrait'])
    heads = next(g['heads'] for g in guests if g['id'] == 'collector')
    if len(heads) != 6 or {h['id'] for h in heads} != {'fencer', 'healer', 'mage', 'boris', 'singer', 'cheat'}:
        raise ValueError('В мешке Коллекционера нужно шесть разных результатов d6')
    payload = script_value(dict(scenes=story, maps=maps, originals=original, guests=guests, sleigh=first_sleigh(),
                                limit=PARTY_MINUTES))
    style = read(HERE / 'book.css')
    if sheets != read(source):
        source.write_text(sheets, encoding='utf-8')
    sheets = sheets.replace('</style>', read(HERE / 'print.css') + '</style>', 1)
    code = read(HERE / 'book.js')
    # Вся разметка книги предшествует снимку HTML, который делает редактор листов.
    # Так скачанная Мастером копия сохраняет и игру, и все правки персонажей.
    sheets = replace_once(sheets, raw, script_value(heroes))
    sheets = replace_once(sheets, '<a class="game-entry gm-only" href="../../index.html"> · К игре ↗</a><a class="game-entry gm-only" href="../../index.html#characters"> · Все персонажи ↗</a>', '')
    sheets = replace_once(sheets, 'Отряд героев — Новогодняя игра 2026–2027 · ' + label,
                          label + ' · Новогодняя игра 2026–2027')
    sheets = replace_once(sheets, '</head>', f'<style id="bookStyle">{style}</style>\n</head>')
    sheets = replace_once(sheets, '</main>', '</main>\n</div>')
    sheets = replace_once(sheets, '<body>', f'<body data-book-name="{label}">\n{book}\n<div id="heroes" hidden>')
    sheets = replace_once(sheets, '<script>', f'''<script id="bookData" type="application/json">{payload}</script>
<script id="bookCode">{code}</script>
<script id="sheetsCode">''')
    # При раздаче персональных копий у каждого героя своя область хранения.
    sheets = sheets.replace('pchk_2026_2027_', 'pchk_guests_v2_')
    sheets = replace_once(sheets, 'if (e.metaKey || e.ctrlKey || e.altKey) return;',
                          'if (document.getElementById("heroes").hidden || document.querySelector("dialog[open]")) return;\n  if (e.metaKey || e.ctrlKey || e.altKey) return;')
    sheets = replace_once(sheets, 'Скачать обновлённый index.html<small>Вшивает текущие правки прямо в файл',
                          'Вся игра · Мастерам<small>Сценарий и все листы с правками')
    sheets = replace_once(sheets, '<button class="dropdown-item" type="button" data-export="html"',
                          '''<button class="dropdown-item" type="button" id="personalFile" role="menuitem">
            <span>Личный HTML игроку<small>Только выбранный герой и его секрет</small></span>
          </button>
          <button class="dropdown-item" type="button" id="packFromSheets" role="menuitem">
            <span>Материалы для печати<small>Наборы игрокам и Мастерам</small></span>
          </button>
          <button class="dropdown-item" type="button" data-export="html"''')
    sheets = replace_once(sheets, 'Все заполненные листы одним файлом',
                          'Для Мастеров · содержит все личные секреты')
    sheets = replace_once(sheets, '<div class="sheet-quick-actions gm-only">',
                          '''<div class="sheet-quick-actions gm-only">
                <button class="paper-btn" type="button" data-original title="Посмотреть исходный лист из папки персонажей">Концепт</button>''')
    sheets = replace_once(sheets, 'showGm: saved.showGm === false ? false : true',
                          'showGm: !document.body.hasAttribute("data-personal")')
    sheets = replace_once(sheets, 'if (key === "m" || key === "ь") {',
                          'if (!document.body.hasAttribute("data-personal") && (key === "m" || key === "ь")) {')
    sheets = replace_once(sheets, 'if (key === "g" || key === "п") {',
                          'if (!document.body.hasAttribute("data-personal") && (key === "g" || key === "п")) {')
    out = GAME / 'index.html'
    out.write_text(sheets, encoding='utf-8')
    # Сохраняем старые ссылки и выдаём Мастерам автономный файл с названием игры.
    named_copy = GAME / 'dist' / 'gm' / (file_stem(title) + '.html')
    named_copy.parent.mkdir(parents=True, exist_ok=True)
    named_copy.write_bytes(out.read_bytes())
    renderer['export_maps'](maps)
    print(f'{out.name} · {len(heroes)} героев · {len(story)} сцен · {sum(s["minutes"] for s in story)} мин · {out.stat().st_size // 1024} КБ')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sync-portraits', action='store_true',
                        help='Обновить портреты в карточках из assets/visual/portraits')
    build(parser.parse_args().sync_portraits)
