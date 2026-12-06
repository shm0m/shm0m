"""Draws the additional skills as a band in the stack's format: one column per domain, its label in grey
mono, its skills as pills. Writes assets/skills-{dark,light}.svg and the phone layout -narrow.svg.
Text is left as SVG text in GitHub's own monospace stack, so the pills read like GitHub's code chips."""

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

def pill(cx, y, text, size, h, pad):
    w = len(text) * EM * size + 2 * pad
    return ('<rect class="p" x="%g" y="%g" width="%g" height="%g" rx="%g"/><text class="c" x="%g" y="%g">%s</text>'
            % (cx - w / 2, y, w, h, h * .24, cx, y + h / 2 + size * .36, esc(text)))

def wide(theme, W=1200, label=19, chip=18, h=30, pad=10, gap=10, top=50):
    """One column per domain, its pills stacked: each column as wide as its longest line, the rest shared out."""
    need = [max(len(d) * EM * label, max(len(s) for s in sk) * EM * chip + 2 * pad) for d, sk in SKILLS]
    spare = (W - sum(need)) / len(need)
    assert spare >= 20, 'pills too wide for the band: lower chip'
    rows = max(len(sk) for _, sk in SKILLS)
    H = round(top + rows * (h + gap) - gap + 18)
    out, x = [head(W, H, theme, label, chip)], 0
    for i, ((domain, skills), n) in enumerate(zip(SKILLS, need)):
        cx = x + (n + spare) / 2
        out.append('<text class="l" x="%g" y="30">%s</text>' % (cx, esc(domain)))
        out += [pill(cx, top + j * (h + gap), s, chip, h, pad) for j, s in enumerate(skills)]
        x += n + spare
        if i < len(SKILLS) - 1:
            out.append('<path d="M%g 8V%d" stroke="%s"/>' % (x, H - 8, THEMES[theme][4]))
    return ''.join(out) + '</svg>'

def narrow(theme, W=628, label=21, chip=22, h=36, pad=11, gap=10, margin=16):
    """Phones: the domains one under the other, the pills of each flowing in centred rows."""
    body, y = [], 0
    for domain, skills in SKILLS:
        y += 34
        body.append('<text class="l" x="%g" y="%g">%s</text>' % (W / 2, y, esc(domain)))
        y += 14
        rows, row, used = [], [], 0
        for s in skills:
            w = len(s) * EM * chip + 2 * pad
            if row and used + gap + w > W - 2 * margin:
                rows.append(row); row, used = [], 0
            used += (gap if row else 0) + w
            row.append((s, w))
        rows.append(row)
        for row in rows:
            x = (W - sum(w for _, w in row) - gap * (len(row) - 1)) / 2
            for s, w in row:
                body.append(pill(x + w / 2, y, s, chip, h, pad))
                x += w + gap
            y += h + gap
        y += 12
    H = round(y)
    return head(W, H, theme, label, chip) + ''.join(body) + '</svg>'

def main():
    for theme in THEMES:
        for name, svg in (('skills-%s' % theme, wide(theme)), ('skills-%s-narrow' % theme, narrow(theme))):
            with open('assets/%s.svg' % name, 'w', encoding='utf-8', newline='\n') as f:
                f.write(svg)
    print('skills band written')

if __name__ == '__main__':
    main()
