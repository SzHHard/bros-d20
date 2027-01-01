"""Старая площадь. Снег, дома и праздничная толпа под игровыми миниатюрами."""
import math
import random


def _use(name, x, y, size=1, color='none', flip=False):
    scale = f'{-size if flip else size} {size}'
    return (f'<use href="#sq-{name}" transform="translate({x:.1f} {y:.1f})'
            f' scale({scale})" fill="{color}"/>')


def _group(name, content):
    return f'<g id="sq-{name}">{content}</g>'


def _bulbs(x, y, end, height, dip, amount):
    """Высота лампочек следует за провисанием шнура."""
    parts = [f'<path d="M{x} {y}Q{(x+end)/2} {(y+height)/2+dip*2} {end} {height}"'
             ' fill="none" stroke="#60462d" stroke-width="1.6"/>']
    for i in range(1, amount):
        t = i / amount
        xx, yy = x+(end-x)*t, y+(height-y)*t+dip*4*t*(1-t)
        parts.append(_use('bulb', xx, yy, 1, ('#fff19f', '#fdb735', '#ed6142', '#fff7bf')[i % 4]))
    return ''.join(parts)


_PAINT = """
<linearGradient id="sq-floor" x1=".2" y1="0" x2=".7" y2="1">
  <stop stop-color="#cddedf"/><stop offset=".28" stop-color="#f8f1dc"/>
  <stop offset=".65" stop-color="#f6edda"/><stop offset="1" stop-color="#c3dade"/>
</linearGradient>
<linearGradient id="sq-snow" x1=".25" y1=".2" x2=".63" y2="1">
  <stop stop-color="#fffef4"/><stop offset=".68" stop-color="#e5f4f0"/><stop offset="1" stop-color="#a7cace"/>
</linearGradient>
<linearGradient id="sq-glass" x1="0" y1="0" x2=".2" y2="1">
  <stop stop-color="#cd612e"/><stop offset=".5" stop-color="#ffb747"/><stop offset="1" stop-color="#fff6ac"/>
</linearGradient>
<linearGradient id="sq-bronze">
  <stop stop-color="#5d9e89"/><stop offset=".38" stop-color="#37766f"/><stop offset="1" stop-color="#163a40"/>
</linearGradient>
<linearGradient id="sq-amber" x1=".2" y1="0" x2=".95" y2=".8">
  <stop stop-color="#fff2a1"/><stop offset=".38" stop-color="#ffc340"/><stop offset="1" stop-color="#dc7d12"/>
</linearGradient>
<radialGradient id="sq-halo">
  <stop stop-color="#fff2a7"/><stop offset=".4" stop-color="#ffbf38" stop-opacity=".6"/>
  <stop offset="1" stop-color="#ffbf38" stop-opacity="0"/>
</radialGradient>
<pattern id="sq-shade" width="5" height="5" patternUnits="userSpaceOnUse">
  <path d="M0 5 5 0" stroke="#492f24" opacity=".38" stroke-width=".9"/>
</pattern>
<pattern id="sq-stone" width="68" height="32" patternUnits="userSpaceOnUse">
  <path d="M0 0 34 16 68 0M0 32 34 16 68 32" stroke="#967b58" fill="none" stroke-width="1"/>
  <path d="M0 2 33 17M36 17 68 2" stroke="#fffbef" stroke-width="2"/>
</pattern>
"""


def _objects():
    return ''.join((
        _group('bulb', """
          <circle cy="5" r="10" fill="url(#sq-halo)" stroke="none"/>
          <path d="M0 0V3" stroke="#65431f" stroke-width="2"/>
          <circle cy="5" r="2.9" stroke="#b7691c" stroke-width=".9"/>
          <circle cx="-.7" cy="4.2" r="1.3" fill="#fffde1" stroke="none"/>
        """),
        _group('lamp', """
          <ellipse cx="6" rx="15" ry="5" fill="#547580" stroke="none" opacity=".26"/>
          <path d="M-8 0h16L4-6 2-32V-53H-2v21L-4-6Z" fill="#315559"/>
          <path d="M-6-6H6M-4-40H4M-4-45H4" stroke="#c89138" stroke-width="2.5"/>
          <circle cy="-64" r="47" fill="url(#sq-halo)" stroke="none"/>
          <path d="M-7-55H7l3-18h-20Z" fill="url(#sq-glass)"/>
          <path d="M-5-72-3-55H3L5-72Z" fill="#fff6aa" stroke-width="1"/>
          <path d="M-12-73H12L0-84ZM0-84v-4M-8-54H8" fill="#30525a"/>
          <path d="M-11-76Q-6-81 0-81L8-76" fill="none" stroke="#fffef2" stroke-width="4"/>
        """),
        _group('walker', """
          <ellipse cx="5" rx="13" ry="3.6" fill="#567783" stroke="none" opacity=".34"/>
          <path d="M-5-11-3-1H-7M4-11 6-1H3" stroke="#4a3630" stroke-width="3.8" fill="none"/>
          <path d="M-9-9Q-7-25-3-25H3Q9-24 9-9Q0-5-9-9Z"/>
          <path d="M-8-11Q1-8 8-11" stroke="#fff0d2" fill="none" stroke-width="2"/>
          <path d="M4-21 1-15-2-15" stroke="#432f25" fill="none"/>
          <path d="M-6-25-9-29-6-29Q-7-36 0-36Q9-36 6-27L4-24Z" fill="#e4a36b"/>
          <path d="M-8-31Q-7-40 0-39Q7-39 8-30H3V-25L0-26V-31Z"/>
          <path d="M-8-31Q-1-33 7-31M-5-24 5-22 11-26" stroke="#ffe4af" fill="none" stroke-width="2.5"/>
          <circle cy="-39" r="2.8" fill="#ffebbe"/>
        """),
        _group('palm', """
          <ellipse cx="16" cy="1" rx="32" ry="7" fill="#587580" opacity=".29" stroke="none"/>
          <path d="M-9 0Q5-52-12-101L-4-104Q12-55 5 0Z" fill="#a56839"/>
          <path d="M-3-96Q11-49 5-1H0Q6-49-7-96Z" fill="#68472d" stroke="none"/>
          <path d="M-7-8 0-3 6-9M-5-18 1-13 6-17M-4-26 3-22 7-27M-3-37 7-32M-3-53 5-47M-5-68 3-64M-8-85 0-80" fill="none"/>
          <path d="M-9-87Q-1-78 2-86M-5-68Q-3-58 6-69M-3-50Q4-40 8-51M-2-34Q3-26 8-35" fill="none" stroke="#fabc37" stroke-width="3"/>
          <path d="M-11 1Q-14-4-5-6L1-4Q11-8 16 1" fill="url(#sq-snow)" stroke="#91afb3"/>
          <g transform="translate(-8 -101)">""" + ''.join(
              f'<g transform="rotate({a}) scale({k})"><path d="M0 0Q38-44 64 6L54-1 56 5 42-5 47 2 30-6 32 0 21-4 22 1Z" fill="{c}"/>'
              '<path d="M1-2Q36-40 61 1Q33-20 1-2Z" fill="url(#sq-snow)" stroke-width="1"/>'
              '<path d="M6-1Q28-18 49-5" stroke="#94ba8d" stroke-width="1.3" fill="none"/></g>'
              for a, k, c in [(-111,.73,'#306c62'),(-36,.84,'#529875'),(-158,.89,'#4f8b68'),
                              (5,1,'#346e5e'),(158,1,'#357b66'),(40,.77,'#246257'),(113,.64,'#266557')]
          ) + '</g>'),
        _group('stall', """
          <ellipse cx="11" cy="2" rx="61" ry="9" fill="#59767f" opacity=".26" stroke="none"/>
          <path d="M-46-56H46V0H-46Z" fill="#703921"/>
          <path d="M-40-49H40V-20H-40Z" fill="url(#sq-glass)"/>
          <path d="M-46 0H46V-20H-46Z" fill="#bf7b40"/>
          <path d="M-38-18V0M-28-18V0M-18-18V0M-8-18V0M2-18V0M12-18V0M22-18V0M32-18V0M42-18V0" stroke="#774621" stroke-width="1"/>
          <path d="M-43-5H43M-43-15H43" stroke="#f0b969" stroke-width="2"/>
          <path d="M-50-23H50V-18H-50Z" fill="#f0bb72"/>
          <path d="M-35-23-37-32H-27L-29-23ZM-18-23V-28L-15-32V-37H-11V-32L-8-28V-23ZM2-23V-30H20V-23ZM26-23V-32H35V-23Z"/>
          <path d="M-54-48-42-70H42L54-48V-43Q45-33 36-43Q27-33 18-43Q9-33 0-43Q-9-33-18-43Q-27-33-36-43Q-45-33-54-43Z"/>
          <path d="M-36-43-28-70H-14L-18-43Q-27-33-36-43ZM0-43V-70H14L18-43Q9-33 0-43ZM36-43 28-70H42L54-48V-43Q45-33 36-43Z" fill="#fff1c9" stroke-width="1"/>
          <path d="M-54-48H54" fill="none"/>
          <path d="M-49-60Q-47-75-32-74Q-21-78-5-74Q9-78 24-73Q48-76 47-60Q35-64 30-59Q10-65-3-59Q-21-65-32-59Z" fill="url(#sq-snow)"/>
        """),
    ))


def _architecture():
    panes = ''.join(_use('pane', x, y, scale) for y, scale in ((-41,1),(-4,1.25))
                    for x in range(-60, 50, 25))
    return ''.join((
        _group('pane', """
          <path d="M-7 0V-16Q0-26 7-16V0Z" fill="url(#sq-glass)"/>
          <path d="M0-20V0M-7-14H7M-10 1H10" stroke-width="1.5"/>
          <path d="M-9-15Q0-30 9-15" fill="none" stroke="#fff0cc" stroke-width="3"/>
        """),
        _group('house', """
          <path d="M-87 1 56-36 143-6 73 13-42 10Z" fill="#547785" stroke="none" opacity=".33"/>
          <path d="M-82-85H59V0H-82Z"/>
          <path d="M59 0V-85L86-94V-12Z" fill="#ab7e5a"/>
          <path d="M59 0V-85L86-94V-12Z" fill="url(#sq-shade)"/>
          <path d="M-82-36H59L86-47M-82-7H59L86-18M-82-72H59L86-83" fill="none"/>
          <path d="M-84-38H60L88-49M-76-76V-8M54-76V-8" fill="none" stroke="#fbe2b0" stroke-width="4"/>
          <path d="M65-60V-74L72-77V-63ZM76-65V-79L83-82V-68ZM65-26V-40L72-43V-29ZM76-31V-45L83-48V-34Z" fill="url(#sq-glass)"/>
          """ + panes + """
          <path d="M-24 0V-21Q-10-43 4-21V0Z" fill="#573e2a"/>
          <path d="M-18-4V-21Q-11-33-3-21V-4Z" fill="#ac6334"/>
          <path d="M-10-23V-4M-24-3H4M-28 1H8"/>
          <path d="M-88-79H60L93-93 62-126H-60Z" fill="#a7432f"/>
          <path d="M-90-86H60L92-99 62-131H-60Z" fill="url(#sq-snow)"/>
          <path d="M60-87 62-131 92-99Z" fill="#8daeb4"/>
          <path d="M61-118 74-94M-66-96H35M-42-102H0M20-113H45M-48-121H-33" stroke="#99b1af" stroke-width="1.4"/>
          <path d="M-43-119V-143H-31V-119M-46-144H-28" fill="#a76140"/>
          <path d="M-46-146H-29" stroke="#fffcf2" stroke-width="5"/>
          <path d="M-30-88V-110L-10-127 10-110V-88Z"/>
          <path d="M-35-109-10-130 16-109" fill="none" stroke="#47392b" stroke-width="5"/>
          <path d="M-36-112-10-133 16-112" fill="none" stroke="#fffdf2" stroke-width="5"/>
          <circle cx="-10" cy="-104" r="9" fill="url(#sq-glass)"/>
          <path d="M-10-113V-95M-19-104H-1"/>""" + _bulbs(-81,-77,54,-77,9,11)),
        _group('clock', """
          <path d="M-49 91V-75H49V91Z" fill="#d7ab76"/>
          <path d="M49-75 71-87V77L49 91Z" fill="#9b7151"/>
          <path d="M-53-69H51L75-81 34-107H-23Z" fill="url(#sq-snow)"/>
          <path d="M-50 54H50L72 42M-51-54H51L73-66" fill="none" stroke-width="6" stroke="#fff0d3"/>
          <path d="M-51 58H51L73 46M-51-50H51L73-62" fill="none"/>
          <path d="M-39 91V76Q-28 57-17 76V91ZM-11 91V76Q0 57 11 76V91ZM17 91V76Q28 57 39 76V91Z" fill="#5f4029"/>
          <circle r="47" fill="url(#sq-amber)"/><circle r="43" fill="#193e50"/>
          <circle r="34" stroke="#ffd780" fill="none"/>
          <circle cy="-5" r="26" stroke="#efa650" fill="#276174"/>
          <circle r="18" stroke="#f8c26d" fill="none"/>
          """ + ''.join(f'<path transform="rotate({a})" d="M0-41V-35" stroke="#ffe7a2" stroke-width="{3 if a%30==0 else 1}"/>'
                       for a in range(0,360,10)) + """
          <path d="M6 0H-28M0 10V-35" stroke="#ffd477" stroke-width="3"/>
          <circle cy="0" cx="-25" r="6" fill="#ffb22f"/>
          <path d="M14 2A9 9 0 1 0 25 13Q14 14 14 2Z" fill="#fff6d1" stroke="none"/>
          <circle r="5" fill="#ffce55"/>
        """),
        _group('tower', """
          <path d="M-31 0V-112H31V-8L18 3H-18Z" fill="#deb47a"/>
          <path d="M18 3V-112H31V-8Z" fill="#98694b"/>
          <path d="M-31-110H-18V3L-31 0Z" fill="#fff0bd"/>
          <path d="M-16 2V-20A16 16 0 0 1 16-20V2" fill="#674632"/>
          <path d="M-30-40H31M-32-84H32" stroke="#894f33" stroke-width="4"/>
          <path d="M-32-43H32M-33-87H33" stroke="#fff1d0" stroke-width="3"/>
          <path d="M-11-50V-69Q0-88 11-69V-50Z" fill="url(#sq-glass)"/>
          <path d="M-11-65H11M0-78V-50M-15-50H15"/>
          <path d="M-35-102Q-13-118 0-169Q14-119 35-102Z" fill="url(#sq-bronze)"/>
          <path d="M-34-107Q-12-131 0-169L16-127 5-134 0-117-7-127Z" fill="url(#sq-snow)"/>
          <path d="M-37-100H37M0-165V-182"/>
          <circle cy="-183" r="4" fill="#f5bb41"/>
          <path d="M0-180Q-15-188-33-181L-23-174-34-169Q-16-174 0-167Z" fill="#c93f2d"/>
        """),
        _group('balcony', """
          <path d="M-61 0H61L57 6H-57Z" fill="#d19249"/>
          <path d="M-60 0V-15H60V0M-55-3H55" fill="none"/>
          <path d="M-60-17H60" stroke="#fff7e5" stroke-width="3"/>
          """ + ''.join(f'<path d="M{x} 0V-15" stroke-width="1.6"/>' for x in range(-55,60,6))
               + '<path d="M-60-14Q-34 10 0-15Q32 10 60-14" fill="none" stroke="#28564a" stroke-width="5"/>'
               + '<path d="M0-15-10-21V-9ZM0-15 10-21V-9Z" fill="#af3422"/>'),
    ))


def _monument():
    return """
    <ellipse cx="25" cy="114" rx="73" ry="12" fill="#6a7e7c" opacity=".4" stroke="none"/>
    <path d="M-58 115V103L-35 93H39L58 103V115L34 125H-35Z" fill="#ae865c"/>
    <path d="M-58 103-35 93H39L58 103 34 113H-35Z" fill="url(#sq-snow)"/>
    <path d="M-42 101V89L-29 81H28L42 89V101L28 108H-28Z" fill="#ccac7d"/>
    <path d="M-42 89-29 81H28L42 89 28 96H-28Z" fill="url(#sq-snow)"/>
    <path d="M-32 86V61H32V86L21 91H-22Z" fill="#916747"/>
    <path d="M-21 91V64H21V91Z" fill="#edca8b"/>
    <path d="M-23 62-16-28H17L23 62 15 67H-14Z" fill="#a77b51"/>
    <path d="M-14 67-11-28H9L15 67Z" fill="#f4d7a1"/>
    <path d="M-7-28-9 60M0-28V60M6-28 9 60" stroke="#b08049" stroke-width="1.5"/>
    <path d="M16-24 22 62 15 67 10-24Z" fill="url(#sq-shade)" stroke="none"/>
    <path d="M-15 77-7 72H7L15 77 7 83H-7Z" fill="url(#sq-amber)" stroke="#855331"/>
    <path d="M-7 77H7" stroke="#9e6726" stroke-width="1.4"/>
    <path d="M-32-38H32L23-20H-22Z" fill="#ad7541"/>
    <path d="M-25-32H25M-21-24H20M-29 67H30" stroke="#ffe5a0" stroke-width="4"/>
    <path d="M-35-39Q-28-47-15-43Q-3-50 10-44Q34-46 35-39Z" fill="url(#sq-snow)"/>
    <g fill="url(#sq-bronze)" stroke="#173e44" stroke-width="2">
      <path d="M-10-94Q-23-91-21-80L-16-63-11-66-13-82-6-86 9-80Q20-81 31-102L26-106 13-94 2-96Z"/>
      <path d="M-14-40-24-44Q-16-46-14-64L-7-75-14-87-11-94 1-96 10-86 4-75 14-41Z"/>
      <path d="M-8-95-9-104Q-11-115 2-111L6-108 5-105 8-101 4-100 3-96Z"/>
      <path d="M3-110Q-4-119-12-109Q-14-99-19-98Q-8-95-4-102L-3-108Z"/>
      <path d="M-11-109Q-6-113 2-110" stroke="#fac358" stroke-width="2" fill="none"/>
      <circle cx="2" cy="-105" r="1" fill="#a6c4a5" stroke="none"/>
      <path d="M-10-45-4-71 2-45M5-44 0-62M-11-89 5-80M-8-93 7-85" stroke="#80b9a2" fill="none"/>
      <path d="M-13-93Q-17-91-19-88M4-93 10-91" stroke="#fffef3" fill="none" stroke-width="4"/>
    </g>
    <circle cx="39" cy="-97" r="37" fill="url(#sq-halo)" stroke="none"/>
    <path d="M25-103Q18-126 38-120L48-114 59-109 57-104 48-102 51-90 46-88 49-71 43-73 39-84 37-68 31-75 33-89 26-96Z" fill="url(#sq-amber)" stroke="#96501c" stroke-width="2.5"/>
    <path d="M45-109Q45-122 35-120Q25-117 31-110Q36-105 39-111Q39-116 35-114M28-99Q36-106 44-98M32-93Q37-97 42-92" stroke="#b96316" fill="none"/>
    <path d="M31-101 39-104 44-101M34-88 38-91 42-88" stroke="#fff5a4" fill="none"/>
    <circle cx="49" cy="-110" r="1.7" stroke="none" fill="#784014"/>
    <path d="M57-119 59-126 61-119 67-117 61-115 59-109 57-115 51-117Z" stroke="#db9833" stroke-width="1" fill="#fffbd3"/>
    """


def _tree():
    parts = ["""
      <ellipse cx="22" cy="162" rx="127" ry="26" fill="#597777" opacity=".32" stroke="none"/>
      <path d="M-15 163V80H15V163Z" fill="#75482f"/>
    """]
    for width, y in [(118,143),(103,94),(84,43),(70,-9),(50,-61),(30,-103)]:
        parts.append(f'<g transform="translate(0 {y}) scale({width/100} {min(1,width/58)})">')
        parts.append("""
          <path d="M0-117Q-40-42-97-17L-78-13-100 0Q-74 6-53-2L-60 7-33 3-35 12-8 6 7 16 27 5 49 12 46 2 74 6 65-4Q90 4 100-3L86-16 99-17Q44-46 0-117Z" fill="url(#sq-bronze)" stroke="#153c3d" stroke-width="3"/>
          <path d="M-92-20Q-58-41 0-116Q39-53 88-20L61-25 66-17 34-30 42-18 9-25-1-15-18-24-39-17-32-29-65-19-56-30Z" fill="url(#sq-snow)" stroke="#296358"/>
          <path d="M-66-40-39-48-49-40-9-54 5-47 14-55 63-42 36-72H-37Z" fill="#176158" stroke="none"/>
          <path d="M-54-40-41-53M-14-32 0-47 13-34M27-42 42-37" stroke="#a9cbcb" stroke-width="2.3" fill="none"/>
          <path d="M-81-18Q-22 15 78-29" stroke="#da8a29" stroke-width="5" fill="none"/>
          <path d="M-81-20Q-22 13 78-31" stroke="#fff08f" stroke-width="2" fill="none"/>
        """)
        parts.append('</g>')
        for i, (x, dy) in enumerate([(-65,-15),(-38,-7),(-11,0),(21,-5),(49,-14),(74,-7)]):
            tint = ['#d53726', '#f4b03d', '#ae1824', '#ffda61'][(i+y) % 4]
            parts.append(f'<g transform="translate({x*width/100:.1f} {y+dy*min(1,width/58):.1f}) scale({min(1,width/65):.2f})">'
                         f'<circle r="6.4" fill="{tint}" stroke="#fff2b2"/>'
                         '<circle cx="-2" cy="-2" r="2" fill="#fff9d0" stroke="none"/></g>')
    for x,y,s,tint in [(-60,164,1,'#b83427'),(-31,170,.74,'#388685'),(35,162,.8,'#ba251c'),(57,170,.95,'#cf7230')]:
        parts.append(f'<g transform="translate({x} {y}) scale({s})" fill="{tint}">'
                     '<path d="M-14-20H14V0H-14ZM-16-25H16V-19H-16Z"/>'
                     '<path d="M-2-25H3V0H-2ZM0-25Q-13-27-9-32Q-5-35 0-25Q6-36 10-32Q14-26 0-25Z" fill="#ffd179" stroke-width="1"/></g>')
    parts.append("""
      <circle cy="-158" r="61" fill="url(#sq-halo)" stroke="none"/>
      <path d="M0-192 8-170 31-170 13-155 20-132 0-145-20-132-13-155-31-170-8-170Z" fill="url(#sq-amber)" stroke="#a25918" stroke-width="3"/>
      <path d="M0-188V-158L-26-168-6-167ZM-17-136 0-158 17-136 0-148Z" fill="#fff6a5" stroke="none"/>
    """)
    return ''.join(parts)


def _ground(points, road, rng):
    parts = ['<rect width="1600" height="1131" fill="url(#sq-floor)" stroke="none"/>']
    # Улицы между фасадами и торцы тротуаров.
    for path in ('M-10 554Q260 431 556 452L955 472Q1187 441 1630 291',
                 'M453-50 612 370 573 607 350 1140', 'M1204-30 937 593 1354 1190'):
        for width, color in [(119,'#b8b4a0'),(115,'#fffcef'),(89,'#e6dac3'),(85,'#f4eddc')]:
            parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}"/>')
    parts.append("""
      <ellipse cx="816" cy="561" rx="660" ry="425" fill="#f6ecd8" stroke="none" opacity=".55"/>
      <rect width="1600" height="1131" fill="url(#sq-stone)" opacity=".19" stroke="none"/>
    """)
    for key, size in [('tree', 194), ('medea', 109)]:
        x, y = points[key]
        y += 139 if key == 'tree' else 103
        for r, w, color in [(size,3,'#bda27b'),(size-10,12,'#fff7de'),(size-19,2,'#a98556'),
                            (size-28,10,'#d1b682'),(size-38,3,'#b89b6f')]:
            parts.append(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.5}" fill="none"'
                         f' stroke="{color}" stroke-width="{w}" opacity=".57" stroke-dasharray="18 {4 if w==10 else 0}"/>')
    for _ in range(235):
        x, y, sx = rng.randrange(1600), rng.randrange(1131), rng.randint(10, 67)
        parts.append(f'<path d="M{x} {y}q{sx*.4} -16 {sx} -2l-11 6 -15 -2Z" fill="#fffef7" opacity=".74" stroke="none"/>')
    # Попарные следы на подтаявшем снегу.
    for _ in range(80):
        x, y, angle = rng.randrange(1550), rng.randrange(1120), rng.randrange(180)
        parts.append(f'<path transform="translate({x} {y}) rotate({angle}) scale(1 .75)"'
                     ' d="M0 0v4M6 10v4M0 20v4M6 30v4M0 40v4M6 50v4" stroke="#8b8369"'
                     ' opacity=".35" stroke-width="3.5"/>')
    # От подмостков к тиру. У самого тракта отпечатки обрываются у колеи.
    x, y = points['stage']
    end, bottom = points['shooting']
    path = f'M{x} {y+107}q-28 94 1 206T{end} {bottom-100}'
    for w, color in [(95,'#d4c5a4'),(91,'#fffdf2'),(75,'#ecd8b0')]:
        parts.append(f'<path d="{path}" stroke="{color}" stroke-width="{w}" opacity=".4" fill="none"/>')
    for dx, start in [(-19, 32), (12, 52)]:
        for side in [0, 1]:
            parts.append(f'<path d="{path}" transform="translate({dx+side*7} 0)" stroke="#a28d6d"'
                         f' stroke-dasharray="4 15" stroke-dashoffset="-{start+side*9}"'
                         ' stroke-width="3.5" opacity=".47" fill="none"/>')
    # Плавный поворот колеи в месте каждого стыка.
    path = f'M{road[0][0]} {road[0][1]}'
    for (x,y), (nx,ny) in zip(road[1:-1],road[2:]):
        path += f'Q{x} {y} {(x+nx)/2} {(y+ny)/2}'
    path += f'L{road[-1][0]} {road[-1][1]}'
    for w, color in [(87,'#b7cbc9'),(82,'#fffdf1'),(69,'#cfb695'),(65,'#eedbb5'),(51,'#fff1cf'),
                     (37,'#ad7a4e'),(31,'#d9bb8c'),(25,'#fff2cc')]:
        parts.append(f'<path d="{path}" stroke="{color}" stroke-width="{w}" fill="none"/>')
    parts.append(f'<path d="{path}" stroke="#c3ac81" stroke-width="2" stroke-dasharray="6 21 3 18" fill="none"/>')
    return ''.join(parts)


def _rim():
    walls = ('#e4b070','#c98258','#dba576','#abd0c7','#edc77f')
    parts = []
    for i, (x, y, s) in enumerate([
        (27,235,1.1),(208,211,1),(375,212,1),(572,167,1.05),(718,175,1.2),
        (914,137,1.1),(1079,111,1.06),(1279,155,1.25),(1479,166,1.2),
        (28,383,1.1),(12,489,.85),(1609,318,.89),
        (32,672,1.15),(-17,796,1.24),(1598,593,1.12),(1616,694,.92),
        (137,1164,1.1),(342,1189,1.2),(508,1236,1),(795,1216,1.18),
        (1376,1180,1.13),(1524,1110,1.12),(1611,981,1.05),
    ]):
        parts.append(_use('house',x,y,s,walls[i%len(walls)],x>1300))
        if i % 3 == 1:
            parts.append(_use('balcony',x+(10 if x>1300 else -10)*s,y-37*s,s))
    for x, y, s in [(655,191,.93),(1211,170,1.05),(1576,348,.95),
                    (51,475,.95),(77,1190,1.18),(1494,1194,1.27)]:
        parts.append(_use('tower',x,y,s))
    parts.append(_use('clock',738,118))
    for x, y, s, flip in [(119,325,.86,True),(100,508,1.05,False),(160,716,.96,True),(61,828,1.23,False),
                          (215,1057,1.3,True),(46,1135,1.28,False),(424,1052,1.13,False),
                          (1532,479,.78,False),(1547,704,.9,False),
                          (1293,1039,1,True),(1539,1007,1.22,False),(912,1085,1.25,True)]:
        parts.append(_use('palm',x,y,s,flip=flip))
    for x, y, s, color in [(346,264,.82,'#34797a'),(454,270,.72,'#b6442d'),
                           (940,580,.72,'#b95834'),(1475,623,.78,'#357b72'),
                           (140,584,.83,'#b54732'),(129,650,.78,'#256d73'),
                           (312,957,.96,'#b64132'),(410,932,.77,'#cb832b'),
                           (1359,918,.92,'#2a7671'),(1465,909,.89,'#b54732')]:
        parts.append(_use('stall',x,y,s,color))
    for chain in [[(397,305),(555,211),(662,256),(869,221)],
                  [(1225,222),(1401,247),(1526,231)],[(50,825),(186,766)],
                  [(235,1039),(361,1018),(487,976)],[(825,981),(943,945)],
                  [(1265,919),(1413,849),(1554,877)]]:
        for (x,y), (x2,y2) in zip(chain,chain[1:]):
            parts.append(_bulbs(x,y-77,x2,y2-77,32,round(math.dist((x,y),(x2,y2))/12)))
        for x,y in chain:
            parts.append(_use('lamp', x, y))
    for x, y in [(116,517),(402,452)]:
        parts.append(_use('lamp', x, y))
    return ''.join(parts)


def _crowd(rng):
    colors = ('#ca3e2b','#226869','#ca7226','#486784','#974258','#5b8554')
    parts = []
    clusters = [(422,352,3),(634,336,2),(793,267,3),(865,362,2),(1234,383,2),
                (1303,467,4),(1451,474,2),(1470,543,1),(127,775,3),(209,561,2),
                (560,574,3),(532,658,2),(619,692,2),(933,667,2),(1167,597,2),
                (922,466,5),(770,909,3),(864,857,2),(292,1012,4),(477,869,2),
                (1371,971,3),(136,1019,2),(1151,470,3)]
    people = []
    for cx, cy, n in clusters:
        for i in range(n):
            people.append((cx+23*(i-(n-1)/2), cy+rng.randint(-13,13)))
    for x,y in sorted(people,key=lambda pair:pair[1]):
        parts.append(_use('walker',x,y,rng.choice((.74,.85,.92,1)),rng.choice(colors),rng.random()<.5))
    return ''.join(parts)


def render(points, road):
    rng = random.Random(2027)
    parts = ['<defs>', _PAINT, _objects(), _architecture(), '</defs>',
             '<g stroke="#47382e" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">',
             _ground(points,road,rng), _rim(), _crowd(rng)]
    for key, drawing in [('medea', _monument), ('tree',_tree)]:
        x, y = points[key]
        parts.append(f'<g transform="translate({x} {y})">{drawing()}</g>')
    parts.append('</g>')
    return ''.join(parts)
