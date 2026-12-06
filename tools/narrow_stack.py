"""Derives the phone layout of the stack band: the four columns of assets/stack-*.svg as a 2x2 grid.
Run again after redrawing stack-dark.svg or stack-light.svg."""
import re

W, H = 1200, 120          # the wide band
CELL = 314                 # widest column of the band
CENTERS = (129, 415, 729, 1043)  # centre of each column in the band

def narrow(svg):
    head, body = svg.split('</defs>', 1)
    body = body[:body.rindex('</svg>')]
    dividers = re.findall(r'<path d="M\d+ 8V112" stroke="(#[0-9a-fA-F]{6})"/>', body)
    columns = re.split(r'<path d="M\d+ 8V112" stroke="#[0-9a-fA-F]{6}"/>', body)
    assert len(columns) == 4 and len(dividers) == 3, 'expected four columns'
    out = []
    for i, col in enumerate(columns):
        row, cell = divmod(i, 2)
        dx = cell * CELL + CELL / 2 - CENTERS[i]
        out.append('<g transform="translate(%g %d)">%s</g>' % (dx, row * H, col))
    for row in range(2):
        out.append('<path d="M%d %dV%d" stroke="%s"/>' % (CELL, row * H + 8, row * H + 112, dividers[0]))
    head = head.replace('viewBox="0 0 %d %d" width="%d" height="%d"' % (W, H, W, H),
                        'viewBox="0 0 %d %d" width="%d" height="%d"' % (2 * CELL, 2 * H, 2 * CELL, 2 * H), 1)
    assert 'viewBox="0 0 %d %d"' % (2 * CELL, 2 * H) in head, 'unexpected size'
    return head + '</defs>' + ''.join(out) + '</svg>'

def main():
    for theme in ('dark', 'light'):
        with open('assets/stack-%s.svg' % theme, encoding='utf-8') as f:
            svg = narrow(f.read())
        with open('assets/stack-%s-narrow.svg' % theme, 'w', encoding='utf-8', newline='\n') as f:
            f.write(svg)
    print('narrow stack written')

if __name__ == '__main__':
    main()
