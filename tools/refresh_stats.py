"""Redraws the profile's statistics cards in greyscale. Run weekly by .github/workflows/stats.yml."""
import re, sys, time, urllib.request, xml.dom.minidom

USER = 'shm0m'
CARDS = 'https://github-profile-summary-cards.vercel.app/api/cards/%s?username=' + USER + '&theme=%s%s'
# file name -> (route, extra query)
ROUTES = {'details': ('profile-details', '')}
THEMES = (('dark', 'github_dark', '#f2f0ea'), ('light', 'github', '#141619'))  # titles in bone / ink

def gray(svg):
    def g(m):
        h = m[1] if len(m[1]) == 6 else ''.join(c * 2 for c in m[1])
        r, gr, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        return '#' + '%02x' % round(.2126 * r + .7152 * gr + .0722 * b) * 3
    return re.sub(r'(?<!href=")#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b', g, svg)

def clear(svg):
    """The card's own background goes: GitHub's page shows through, in every theme."""
    return re.sub(r'(<rect x="1" y="1"[^>]*?)fill="#[0-9a-fA-F]{3,6}"', r'\1fill="none"', svg, count=1)

def fetch(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'profile-stats'})
            svg = urllib.request.urlopen(req, timeout=90).read().decode()
            root = xml.dom.minidom.parseString(svg.encode()).documentElement
            # a third party's file goes into the repo: only a real, script-free card is accepted
            assert root.tagName == 'svg' and len(svg) > 1500 and '<script' not in svg.lower(), 'not a card'
            assert 'something went wrong' not in svg.lower(), 'error card'
            return svg
        except Exception as e:
            if attempt == 2:
                sys.exit('%s: %s' % (url, e))
            time.sleep(20)

def main():
    assert gray('fill="#0366d6"') == 'fill="#595959"' and gray('href="#abc"') == 'href="#abc"'
    assert clear('<rect x="1" y="1" rx="5" fill="#111111">') == '<rect x="1" y="1" rx="5" fill="none">'
    out = {}
    for name, (route, extra) in ROUTES.items():
        for theme, service_theme, title in THEMES:
            svg = fetch(CARDS % (route, service_theme, extra))
            out['%s-%s' % (name, theme)] = clear(gray(re.sub('#0366d6', title, svg, flags=re.I)))
    for name, svg in out.items():  # written only once every card has arrived
        with open('assets/%s.svg' % name, 'w', encoding='utf-8', newline='\n') as f:
            f.write(svg)
    print('%d cards refreshed' % len(out))

if __name__ == '__main__':
    main()
