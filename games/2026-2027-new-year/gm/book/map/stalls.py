"""Семь мест на Старой площади. Начало координат каждой миниатюры в её центре."""


def _path(d, fill='none', stroke=None, width=None):
    line = f' stroke="{stroke}"' if stroke else ''
    size = f' stroke-width="{width}"' if width is not None else ''
    return f'<path d="{d}" fill="{fill}"{line}{size}/>'


def _dot(x, y, r, fill, ry=None, width=1.4):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{ry or r}" '
            f'fill="{fill}" stroke-width="{width}"/>')


def _place(x, y, art, scale=1, angle=0):
    return f'<g transform="translate({x} {y}) rotate({angle}) scale({scale})">{art}</g>'


def _shadow(x, y, w, h):
    return f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" fill="#48707c" opacity=".28" stroke="none"/>'


def _spark(x, y, scale=1):
    return _place(x, y, _path('M0-11 2-2 8 0 2 2 0 11-2 2-8 0-2-2Z', '#fff5bf', '#ce8732', 1), scale)


def _lights(x, y, w, dip=9, count=9):
    parts = [_path(f'M{x} {y}q{w/2} {dip*2} {w} 0', 'none', '#493932', 2)]
    for i in range(count):
        t = (i+.5)/count
        a, b = round(x+w*t, 1), round(y+4*dip*t*(1-t), 1)
        parts += [_dot(a, b, 11, 'url(#stall-glow)', width=0),
                  _dot(a, b+1, 3, '#ffdb66' if i%3 else '#f2753f', width=1),
                  _dot(a-.6, b, 1.5, '#fffbd0', width=0)]
    return ''.join(parts)


def _stall(color, goods, sign, peak=False):
    # Ткань натянута на семь рёбер. У лавки масок приподнят конёк.
    parts = [
        _shadow(7, 64, 94, 13),
        _path('M-79-39H73V60L57 69H-79Z', '#694434'),
        _path('M57-33 76-41V60L57 69Z', '#925b3e'),
        _path('M57-33 76-41V60L57 69Z', 'url(#stall-hatch)', 'none'),
        _path('M-74-6H52V38H-74Z', '#87573a', 'none'),
        _path('M-72 4H51M-72 17H51M-70-10H52', stroke='#60402e', width=1.3),
        _path('M-77-28V62M54-28V63', stroke='#d29a58', width=6),
        _path('M-80 37H57V67H-80Z', color),
        _path('M-74 42H51V62H-74Z', 'none', '#f0b858', 1.3),
        _path('M-61 41V63M37 41V63', stroke='#583a2c', width=1),
        _path('M-85 31-66 24H81L60 33V39H-85Z', '#e8b475'),
        _path('M-85 32H60L81 24V30L60 39', '#b57943'),
        goods, _lights(-72, 43, 120),
        _path('M-90-25-51-58H69L88-31 66-19Z', '#824832'),
        _path('M66-20 60-57 88-33V-25L66-13Z', color),
        _path('M66-20 60-57 88-33V-25L66-13Z', 'url(#stall-hatch)', 'none'),
    ]
    for i in range(7):
        x = -90 + i*22
        y = -59 - (18-abs(3.5-i)*5 if peak else 0)
        h = y + (5 if i >= 3 else -5) if peak else y
        d = f'M{x} -24L{-59+16*i} {y}H{-43+16*i}V{h}L{x+22}-24v7q-11 13-22 0Z'
        parts.append(_path(d, '#ffedc5' if i%2 else color, width=1.7))
    snow = ('M-74-42Q-67-56-49-59L-7-82 58-63Q72-67 80-45L50-48Q20-49-6-64'
            'Q-32-50-47-52Q-54-39-74-42Z' if peak else
            'M-75-42Q-68-62-54-61Q-29-69-8-63Q5-69 28-63Q67-73 79-43'
            'Q63-41 48-50Q27-46 20-50Q-7-43-26-50Q-35-44-49-48Q-62-39-75-42Z')
    parts += [_path(snow, 'url(#stall-snow)'),
              _path('M-89-24H64L87-34', 'none', '#6b402d', 1.5),
              _path('M-82-21H58', 'none', '#ffcf73', 1.5),
              _place(-10, -51 if not peak else -59, sign)]
    return ''.join(parts)


def _fruit(x, y, scale=1, angle=0):
    return _place(x, y, _dot(0, 0, 10, 'url(#stall-fruit)', 9) +
                  _path('M-7-2Q-5-7-1-6', stroke='#ffe388', width=2) +
                  _path('M0-7Q4-17 13-12Q10-5 0-7Z', '#417547', width=1.4),
                  scale, angle)


def _citrus():
    goods = []
    for row, n in enumerate((3, 5, 7)):
        for i in range(n):
            goods.append(_fruit(-11 + (i-(n-1)/2)*17, -3+row*13, 1, (-24, 10, 45)[(i+row)%3]))
    crate = _path('M-27 4H12L23 0V29L12 34H-27Z', '#d99854')
    crate += _path('M12 4V34L23 29V0Z', '#8c5337') + _path('M-26 14H12L23 10M-26 24H12L23 20', width=1.3)
    crate += _path('M-22 6V31M7 6V31', stroke='#885032', width=3)
    crate += _fruit(-1, -13, .8) + _fruit(-15, -5, .85, -36) + _fruit(2, -4, .91) + _fruit(14, -5, .68)
    return (_stall('#266861', ''.join(goods), _fruit(0, 0, 2.08, -10)) +
            _place(70, 40, crate) + _fruit(38, 69, .83, 34) + _fruit(23, 72, .75, -55))


def _barrel(x, y, scale):
    return _place(x, y,
        _path('M-17-42Q-23-21-17-2Q0 7 17-2Q23-21 17-42Z', '#b7703b') +
        _path('M-10-41Q-15-20-10 0M0-40V2M10-40Q15-20 10 0', width=1.2) +
        _path('M-19-35Q0-26 19-35V-30Q0-21-19-30ZM-19-13Q0-4 19-13V-8Q0 1-19-8Z', '#739287', width=1.4) +
        _dot(0, -42, 17, '#e3a562', 5) + _dot(6, -42, 3, '#654331', 2), scale)


def _punch():
    cherry = (_path('M-10 3Q1-2 2-20Q15-10 12 6', width=3.2) +
              _path('M1-18Q-6-30-20-21Q-14-12 1-18Z', '#3e7560') +
              ''.join(_dot(x, 6, 11, '#c62b31', width=2)+_dot(x-3, 2, 3, '#ffe6ad', width=0)
                      for x in (-10, 12)))
    pot = (_path('M-16-7C-42-18-32 11-15 9M16-7C42-18 32 11 15 9', stroke='#382b29', width=7) +
           _path('M-16-7C-42-18-32 11-15 9M16-7C42-18 32 11 15 9', stroke='#e6aa49', width=3) +
           _path('M-6-25H6V-18L18-13C28 2 15 13 7 17V22L15 26H-15L-7 22V17C-17 13-28 2-18-13L-6-18Z', 'url(#stall-brass)') +
           _path('M-21-12H21M-10 17H10M-8-23H8', width=3) +
           _path('M-14-7Q-18 4-10 9', stroke='#fffac2', width=3) +
           _dot(0, 5, 5, '#d79539') + _path('M0 5H-9V10M-6 5V0M-9 0H-3', width=3))
    cups = ''.join(_place(x, 23,
        _path('M6-5Q17-7 14 1Q14 5 7 5', width=2.4) +
        _path('M-8-7H8L6 7H-6Z', '#f7e7be') + _dot(0, -7, 8, '#ab2634', 2))
        for x in (-62, -39, 37))
    steam = _path('M-62 12Q-56 7-62 2T-61-9M-38 10Q-32 6-38 2T-38-7M37 12Q43 8 37 4T37-8',
                  stroke='#fbebc5', width=1.7)
    return (_stall('#b53129', _place(0, 9, pot, .84) + cups + steam, cherry) +
            _barrel(80, 59, .95) + _barrel(57, 73, 1.06))

def _masks():
    eyes = _dot(-8, -1, 4, '#332e2a', 3) + _dot(8, -1, 4, '#332e2a', 3)
    fox = (_path('M-19-21-6-13H6L19-21 17-7 22 2 0 19-22 2-17-7Z', '#e37930') +
           _path('M-20 2Q-6 1 0 12Q6 1 20 2L0 18Z', '#fff4d1', 'none') +
           _path('M-4 11H4L0 16Z', '#352927') + eyes)
    bear = (_dot(-15, -12, 7, '#a57248') + _dot(15, -12, 7, '#a57248') +
            _dot(0, 0, 18, '#ab7445') + _dot(0, 8, 10, '#fbd996', 8) +
            _dot(0, 6, 4, '#352927', 3) + eyes)
    owl = (_path('M-22-18-1-10 22-18 16 9 0 19-17 9Z', '#639f98') +
           _dot(-9, -1, 9, '#ffe6af') + _dot(9, -1, 9, '#ffe6af') + eyes +
           _path('M-4 5 0 12 4 5Z', '#f1ab37'))
    sign = (_path('M-18-2Q-37-19-19-27Q-7-22-8-1M-16-5Q-38-9-34-20Q-23-23-16-5', '#c74531') +
            _path('M-30-10Q-11-14 0-5Q11-14 30-10L23 7Q10 16 0 6Q-10 16-23 7Z', 'url(#stall-brass)') +
            _path('M-19-3Q-10-4-6 4Q-18 6-19-3M19-3Q10-4 6 4Q18 6 19-3', '#463127'))
    rack = _path('M-54 30V8M-11 30V5M33 30V8', width=4)
    return _stall('#355a69', rack + _place(-53, 8, fox, 1, -8) +
                  _place(-11, 8, bear) + _place(33, 8, owl, 1, 9), sign, True)


def _stage():
    parts = [
        _shadow(5, 80, 150, 20),
        _path('M-125-73H125V52H-125Z', '#264559'),
        _path('M-114-67V47M-91-67V47M-57-67V47M34-67V47M87-67V47M109-67V47',
              stroke='#203746', width=6),
        _path('M-145 65H145V81H-145Z', '#934b31'),
        _path('M-145 65-125 37H125L145 65Z', '#dda765'),
        _path('M-134 50H134M-140 58H140M-69 38-79 65M61 37 72 65M20 37 25 65', width=1),
        _path('M-50 65H50L58 75V82H-58V75ZM-58 82H58L66 90V97H-66V90Z', '#ecc084'),
        _path('M-58 75H58V82H-58ZM-66 90H66V97H-66Z', '#a76439'),
        _lights(-142, 66, 87, 10, 6), _lights(55, 66, 87, 10, 6),
    ]
    for direction in (-1, 1):
        parts.append(f'<g transform="scale({direction} 1)">')
        parts += [
            _path('M0-75H132V46Q108 58 89 42Q107 21 96 1Q44-8 0-64Z', '#bc392e'),
            _path('M15-63Q57-13 97-8Q70-17 44-60M105-57Q112-20 103-5L118-44'
                  'M106 6 97 45 109 43M120-3 125 47 118 44', '#852632', 'none'),
            _path('M9-62Q44-16 98-4M34-62Q70-23 98-17M93-55Q100-28 96-22M107 10 103 38',
                  stroke='#ffbc5c', width=2),
            _path('M95-6 130-14V-4L95 4Z', 'url(#stall-brass)'),
            _path('M103 0Q96 8 89 10L86 25 78 21 86 10', '#ffc563'),
            _path('M0-87H117L143-67V-58H0Z', '#a33429'),
            _path('M0-93Q31-104 72-92Q123-102 143-68Q120-66 110-73Q85-66 55-75Q32-67 0-76',
                  'url(#stall-snow)'),
            _lights(4, -68, 131, 13),
            '</g>'
        ]
    parts += [
        _path('M0-108 7-93 25-92 12-81 16-64 0-73-16-64-12-81-25-92-7-93Z', 'url(#stall-brass)'),
        _shadow(-38, 49, 34, 6), _shadow(31, 50, 49, 6),
        # Волшебник приподнял палочку.
        _path('M-55 40-60 49H-43L-38 40H-30V49H-12L-25 38Z', '#523932'),
        _path('M-46-2-68 9-75-1-81 20-53 16-65 40Q-42 49-16 39L-31 9-5 8-10-10-31-2Z', '#725584'),
        _path('M-57 30-62 40Q-25 48-17 38L-26 29Q-36 36-57 30', '#59426c', 'none'),
        _path('M-62 37Q-42 45-20 36M-53 15-29 16M-12-8-7 8', stroke='#efb54e', width=3),
        _dot(-39, -11, 14, '#f6b678'),
        _path('M-49-9Q-41 3-26-9Q-25 7-39 14Q-51 6-49-9Z', '#fff4d9'),
        _path('M-61-18-53-22-40-49-22-44-34-41-24-23-15-18Q-39-12-61-18Z', '#856393'),
        _path('M-52-24Q-38-20-25-24', stroke='#ffd46b', width=4),
        _dot(-39, -12, 1.5, '#383031'), _dot(-30, -12, 1.5, '#383031'),
        _path('M-38-6Q-35-2-32-6', width=1.5),
        _path('M-7 1 11-32', stroke='#ffdd96', width=4), _dot(-6, -3, 5, '#ffc086'),
        _dot(-74, -3, 5, '#ffc086'),
        _spark(11, -32, 1.2), _spark(38, -21, .74), _spark(57, -36, .55),
        _spark(-72, -19, .7), _spark(-41, -34, .52),
        # Закрытая крышка с латунными полосами.
        _path('M2 22Q3 2 19 2H66Q78 2 78 16V43L66 50H2Z', '#a45027'),
        _path('M66 50V21Q66 5 56 2H68Q79 4 78 18V43Z', '#713829'),
        _path('M4 12 67 12M2 35H66L78 29', width=1.2),
        _path('M10 49V22Q10 7 17 3H24Q18 8 18 22V49ZM49 49V22Q49 7 43 3H51Q57 8 57 22V49Z'
              'M2 20H66L78 14V20L66 26H2Z', '#f5ba4f', width=1.5),
        _path('M28 21H40V33L34 37 28 33Z', 'url(#stall-brass)'),
        _dot(34, 27, 1.6, '#412c26'), _path('M34 28V31', width=2.5),
        _spark(24, 38, .66), _spark(44, 38, .66), _spark(33, 11, .66)
    ]
    return ''.join(parts)


def _shooting():
    duck = (_path('M-6 11Q-17 10-15-4L-6-1Q3 0-1-5C-10-16 10-23 10-10V-4Q17 9 8 11Z',
                  '#ffcb45') + _path('M9-11 18-7 9-5Z', '#ef7328', width=1.5) +
            _dot(5, -11, 1.4, '#342c28') +
            _path('M-10 1Q7-2 4 5Q-4 11-10 1Z', '#ed902c', width=1.2))
    parts = [_shadow(0, 76, 115, 12),
             _path('M-107-54H60V61H-107Z', '#295467'),
             _path('M-112 65V-54H-102V65ZM48 65V-54H58V65Z', '#b6743b'),
             _path('M-117-48-98-67H47L68-48V-40H-117Z', '#ae332a'),
             _path('M-117-53Q-104-79-69-69Q-48-78-18-70Q44-82 68-53Q36-57 16-54'
                   'Q-20-58-49-54Q-72-59-117-53Z', 'url(#stall-snow)'),
             _path('M-108 7H54V16H-108Z', '#d4934e'),
             _lights(-106, -43, 158, 9),
             _dot(-28, -61, 24, '#bd3729'), _dot(-28, -61, 17, '#fff2d4'),
             _dot(-28, -61, 10, '#cf3727'), _dot(-28, -61, 4, '#ffcf71')]
    parts.extend(_place(x, -6, duck, 1.14) for x in (-77, -27, 21))
    parts += [_path('M-115 47-97 29H53L65 46V74H-115Z', '#c8874b'),
              _path('M-115 46H65V52H-115Z', '#e9b975'),
              _path('M-110 52Q-81 80-50 52Q-20 80 10 52Q35 78 61 52', stroke='#963527', width=4)]
    for x in (-84, -27, 31):
        for dx, y in ((0, 23), (-14, 36), (2, 37), (15, 37)):
            parts.append(_dot(x+dx, y, 9, 'url(#stall-snow)'))
    # На вывеске тира — золотая монета с тиснёной единицей.
    parts += [
        _path('M75 72V-50H85V72Z', '#97532e'),
        _path('M50-40H96V-50H50Z', '#be7944'),
        _path('M71 17L56 67 74 58 84 71 90 17Z', '#c43a25'),
        _path('M80 20L98 67 107 51 121 55 98 13Z', '#a32422'),
        _dot(84, 0, 38, '#a3561a'), _dot(84, -4, 38, 'url(#stall-brass)'),
        _dot(84, -4, 32, '#ffbe37'), _dot(84, -4, 28, 'url(#stall-brass)', width=0),
        _path('M71-15 85-23H90V9H98V15H71V9H79V-12L71-9Z', '#9a4e13', '#71370e', 1.4),
        _path('M55-24Q64-38 79-38', stroke='#fff9bd', width=4),
        _spark(110, -31, 1.2), _spark(52, 9, .67)
    ]
    return ''.join(parts)

def _sculpture():
    # Лебедь, блок для следующей работы и брошенные на минуту инструменты.
    parts = [_shadow(-26, 63, 91, 17), _shadow(66, 42, 51, 14),
             '<g stroke="#315d70">',
             _path('M42 41V-28L66-46 106-37V30L84 50Z', 'url(#stall-ice)'),
             _path('M42-28 66-46 106-37 83-21Z', '#e8fffa'),
             _path('M83-21 106-37V30L84 50Z', '#75b8cc'),
             _path('M45-21 65-15 44 22ZM48 39 80-16 82 19Z', '#ecffff', 'none'),
             _path('M-110 31-93 16H11L35 30V50L16 68H-94L-110 56Z', '#74b3c5'),
             _path('M-110 31-92 16H11L35 30 16 45H-94Z', '#eafffc'),
             _path('M-94 45H16V68H-94Z', '#a7e1ea'),
             _path('M-82 47-92 64H-78L-66 47ZM-57 47-68 64H-62L-51 47Z', '#e8ffff', 'none'),
             _path('M-111-29Q-88-35-64-17L-82-71Q-36-57-22-8'
                   'C-1-2-25-38-20-60Q-15-88 14-76L27-64 10-60'
                   'C-11-72 15-18 10 6Q8 39-44 38Q-85 37-92 9Z', 'url(#stall-ice)'),
             _path('M-82-71-64-18-29 0-55-44Z', '#6db1c8'),
             _path('M-108-28-69-36-100-59Q-74-60-46-39Q-17-20-24 4'
                   'Q-31 32-74 16L-95-8-73-4Z', '#ade1e9'),
             _path('M-95-57-66-37-36-20-49-37ZM-98-27-67-15-34-9-64-32ZM-87-6-64 11-41 12Z',
                   '#edffff', 'none'),
             _path('M-14-66Q-8-77 5-73M-15-57Q-14-39-5-20M-4 10Q-10 27-39 30',
                   stroke='#f5ffff', width=4),
             _dot(7, -70, 2, '#285d70'),
             _path('M15-74 28-64 12-61Z', '#669cb8'),
             _spark(-77, -47), _spark(-20, -69), _spark(-3, 42, .7),
             _spark(86, -23, 1.3),
             _path('M-107 74-102 61-91 72ZM-84 77-72 72-64 79ZM-112 57-116 44-103 51Z'
                   'M13 75 22 59 32 68ZM37 66 47 54 53 66ZM94 65 98 50 109 58Z', '#c1eef6', width=1.4),
             '</g>',
             _path('M57 55 91 75 88 81 53 60Z', '#d59c54'),
             _path('M39 61 53 36 71 46 57 71Z', '#9f6339'),
             _path('M42 56 60 66M50 41 67 51', stroke='#e5ad69', width=3),
             _path('M42 82 75 65 80 71 47 86Z', '#a5bfbe'),
             _path('M68 67 101 49 106 58 72 74Z', '#b75631')]
    return ''.join(parts)


def _deer():
    parts = [_shadow(-5, 68, 133, 11),
             # На створе финиша.
             _path('M-110 45V-76', stroke='#704632', width=5),
             _dot(-110, -78, 5, '#ffd163'),
             _path('M-110-72H-46V-40H-110Z', '#fff8df')]
    for row in range(3):
        for col in range(row%2, 6, 2):
            parts.append(_path(f'M{-110+col*10.66} {-72+row*10.66}h10.7v10.7h-10.7Z',
                               '#2e494d', 'none'))
    parts += [
        _path('M-21 17Q42 57 95-13M-21 19Q20 67 85 4', stroke='#723d26', width=3),
        _path('M-114 49H-23Q-7 48-9 36M-127 64H-31Q-9 64-11 51Q-12 44-19 46'
              'M-110 61-102 39M-52 61-58 41', width=7),
        _path('M-114 49H-23Q-7 48-9 36M-127 64H-31Q-9 64-11 51Q-12 44-19 46'
              'M-110 61-102 39M-52 61-58 41', stroke='#f5bf54', width=3.3),
        _path('M-128-9-103-18-76 14-12 4-29 32-109 39Z', '#8e2b29'),
        _path('M-111 2-90-7-73 9-35 10-50 28H-99Z', '#305954'),
        _path('M-133-11Q-118-18-110 0Q-98 25-48 19Q-32 18-31 7Q-32-3-17 1'
              'Q-7 4-19 19L-39 46H-112Z', '#c43427'),
        _path('M-126-4Q-116 33-49 25Q-33 23-25 11M-110 41H-42L-18 10', stroke='#ffc460', width=3),
        _dot(-127, -11, 6, '#ffd363'), _dot(-22, 5, 5, '#ffd363'),
        _spark(-89, 31, .67), _spark(-74, 33, .67), _spark(-59, 33, .67),
        # Дальние ноги.
        _path('M27 16 38 20 29 39 24 57 17 58 21 34ZM67 16 80 17 98 35 94 55 87 55 88 39Z', '#875137'),
        _path('M16 53 24 53V60H13ZM86 52 94 51 95 57H84Z', '#473128'),
        _path('M13 5Q-2-10 14-8L22-2Q33-10 54-5Q75 0 87-34L101-24 90 13'
              'Q87 21 78 25L91 44 113 48 118 55 88 53 68 27'
              'Q48 32 35 22L22 38 6 54-2 52 14 34Q9 17 13 5Z', '#ad6338'),
        _path('M0 48 7 53 2 58-7 55ZM110 46 118 47 122 56 112 56Z', '#4e332a'),
        _path('M21 4Q31-6 45 0M21 12 25 9', stroke='#e4a368', width=3),
        _path('M35 18Q50 26 66 19L73 24Q57 33 35 18M95-25 100-19 91 14 78 20 82 10 76 11Z',
              '#fff0ce', 'none'),
        _path('M34-6Q51-2 65-5L61 12 46 17 33 9Z', '#246159'),
        _path('M35 5 46 12 60 8', stroke='#f3bd51', width=2),
        _path('M73-14Q80-3 96-3L93 5Q78 4 69-8Z', '#ce382b'),
        _path('M-22 9Q27 16 75-5', stroke='#703920', width=3.2),
        _path('M-22 9Q27 16 75-5', stroke='#ffd173', width=1.1),
        _dot(76, -2, 3, '#ffd465'), _dot(85, 3, 4, '#ffd465'), _dot(93, 6, 4, '#ffd465'),
        _path('M88-30Q72-30 69-43Q77-46 92-39Q103-47 114-35L132-28'
              'Q138-18 124-17L101-19 93-12', '#ba7441'),
        _path('M109-28 129-24 128-18 106-20Z', '#f7dbac', 'none'),
        _dot(130, -25, 5, '#402d2a'), _dot(106, -33, 2.4, '#352720'),
        _path('M117-33 113-19M113-20 95-27', stroke='#853928', width=3),
    ]
    antlers = ('M92-39Q73-56 53-54Q35-54 31-71M53-54Q42-63 48-76M73-50Q58-56 66-69'
               'M100-43Q82-62 87-82M89-61Q100-65 102-78M96-49Q114-52 118-64')
    parts += [_path(antlers, width=6), _path(antlers, stroke='#ce9650', width=2.6)]
    return ''.join(parts)


def _defs():
    colors = {
        'snow': ('#fffdf5', '#fffdf5', '#c0d9df'),
        'brass': ('#de8934', '#fff59b', '#e99b32'),
        'fruit': ('#ffc138', '#ff9e17', '#e96315'),
        'ice': ('#d4f8fb', '#99d7e4', '#4e97bc')
    }
    parts = ['''<defs>
        <pattern id="stall-hatch" width="5" height="5" patternUnits="userSpaceOnUse">
          <path d="M0 5 5 0" stroke="#31281e" stroke-width=".8" opacity=".5"/>
        </pattern>
        <radialGradient id="stall-glow">
          <stop stop-color="#ffed8b"/><stop offset="1" stop-color="#ff9c3a" stop-opacity="0"/>
        </radialGradient>''']
    for name, (a, b, c) in colors.items():
        parts.append(f'<linearGradient id="stall-{name}" x2="1" y2=".38"><stop stop-color="{a}"/>'
                     f'<stop offset=".41" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient>')
    return ''.join(parts) + '</defs>'


def render(points):
    parts = [_defs(), '<g stroke="#43362c" stroke-width="2.3" stroke-linejoin="round" stroke-linecap="round">']
    for name, draw in [('stage', _stage), ('citrus', _citrus), ('shooting', _shooting),
                       ('sculpture', _sculpture), ('punch', _punch), ('masks', _masks), ('deer', _deer)]:
        x, y = points[name]
        parts.append(f'<g id="stall-{name}" transform="translate({x} {y})">{draw()}</g>')
    return ''.join(parts) + '</g>'
