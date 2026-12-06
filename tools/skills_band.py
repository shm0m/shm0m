"""Draws the additional skills under the stack, as horizontal lists: each domain's label in the stack's grey
mono, right-aligned against a divider, its skills as pills in a row to the right.
Writes assets/skills-{dark,light}.svg and the phone layout assets/skills-{dark,light}-narrow.svg, where each
label sits above its pills. Text stays SVG text in GitHub's own monospace stack, so the pills read like
GitHub's code chips."""
from itertools import combinations

SKILLS = (
    ('AI security', ('LLM red teaming', 'adversarial ML', 'alignment', 'evals')),
    ('offensive security', ('reverse engineering', 'agentic offensive tooling')),
    ('AI engineering', ('agentic AI', 'RAG', 'algorithms & data structures')),
    ('defense & investigation', ('vulnerability management', 'threat modeling', 'architecture hardening',
                                 'incident response', 'forensics')),
)
THEMES = {  # label, pill text, pill fill and opacity, divider: the stack's greys and GitHub's code chips
    'dark': ('#9aa4af', '#f0f6fc', '#656c76', .2, '#30363d'),
    'light': ('#59636e', '#1f2328', '#818b98', .12, '#d1d9e0'),
}
MONO = 'ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace'
EM = .6  # advance of a monospace character, in ems

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;')

def alt():
    return '. '.join('%s: %s' % (d, ', '.join(s)) for d, s in SKILLS)

def head(w, h, theme, label, chip):
    lc, tc, pc, po, _ = THEMES[theme]
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">'
            '<title>%s</title><style>text{font-family:%s;text-anchor:middle}.l{fill:%s;font-size:%gpx}'
            '.c{fill:%s;font-size:%gpx}.p{fill:%s;fill-opacity:%g}</style>'
            % (w, h, w, h, esc(alt()), esc(alt()), MONO, lc, label, tc, chip, pc, po))

def pill(x, y, text, size, h, pad):
    """A pill whose left edge is x; returns its markup and width."""
    w = len(text) * EM * size + 2 * pad
    return ('<rect class="p" x="%g" y="%g" width="%g" height="%g" rx="%g"/><text class="c" x="%g" y="%g">%s</text>'
            % (x, y, w, h, h * .24, x + w / 2, y + h / 2 + size * .36, esc(text))), w

def lines(skills, size, pad, gap, room, balance):
    """Breaks a domain's pills into rows that fit in room. Left-aligned rows fill up like wrapped text;
    centred rows take the fewest lines with the breaks that even them out."""
    widths = [len(s) * EM * size + 2 * pad for s in skills]
    assert max(widths) <= room, 'a pill is wider than the band: lower chip'
    if not balance:
        rows, used = [[]], -gap
        for s, w in zip(skills, widths):
            if rows[-1] and used + gap + w > room:
                rows.append([]); used = -gap
            rows[-1].append(s); used += gap + w
        return rows
    span = lambda a, b: sum(widths[a:b]) + gap * (b - a - 1)
    for n in range(1, len(skills) + 1):
        fits = []
        for cuts in combinations(range(1, len(skills)), n - 1):
            edges = (0,) + cuts + (len(skills),)
            longest = max(span(a, b) for a, b in zip(edges, edges[1:]))
            if longest <= room:
                fits.append((longest, edges))
        if fits:
            edges = min(fits)[1]
            return [skills[a:b] for a, b in zip(edges, edges[1:])]

def wide(theme, W=1200, label=19, chip=18, h=30, pad=10, gap=10, rule=14, top=12, between=12):
    """Labels right-aligned in a left column, a divider, then each domain's pills in rows."""
    lw = max(len(d) for d, _ in SKILLS) * EM * label
    x0 = lw + 2 * rule
    body, y = [], top
    for domain, skills in SKILLS:
        body.append('<text class="l" x="%g" y="%g" style="text-anchor:end">%s</text>'
                    % (lw, y + h / 2 + label * .34, esc(domain)))
        for row in lines(skills, chip, pad, gap, W - x0 - 4, balance=False):
            x = x0
            for s in row:
                markup, w = pill(x, y, s, chip, h, pad)
                body.append(markup)
                x += w + gap
            y += h + gap
        y += between - gap
    H = round(y - between + top)
    body.append('<path d="M%g 8V%d" stroke="%s"/>' % (lw + rule, H - 8, THEMES[theme][4]))
    return head(W, H, theme, label, chip) + ''.join(body) + '</svg>'

def narrow(theme, W=628, label=21, chip=22, h=36, pad=11, gap=10, margin=16):
    """Phones: each label centred above its pills, which wrap in centred rows."""
    body, y = [], 0
    for domain, skills in SKILLS:
        y += 34
        body.append('<text class="l" x="%g" y="%g">%s</text>' % (W / 2, y, esc(domain)))
        y += 14
        for row in lines(skills, chip, pad, gap, W - 2 * margin, balance=True):
            x = (W - sum(len(s) * EM * chip + 2 * pad for s in row) - gap * (len(row) - 1)) / 2
            for s in row:
                markup, w = pill(x, y, s, chip, h, pad)
                body.append(markup)
                x += w + gap
            y += h + gap
        y += 12
    return head(W, round(y), theme, label, chip) + ''.join(body) + '</svg>'

def main():
    for theme in THEMES:
        for name, svg in (('skills-%s' % theme, wide(theme)), ('skills-%s-narrow' % theme, narrow(theme))):
            with open('assets/%s.svg' % name, 'w', encoding='utf-8', newline='\n') as f:
                f.write(svg)
    print('skills written')

if __name__ == '__main__':
    main()
