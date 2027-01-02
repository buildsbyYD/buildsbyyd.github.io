"""Puts the newest YouTube videos into apps/index.html, between the videos:start and videos:end comments.
Run by .github/workflows/videos.yml once a day. Self-check: python tools/latest_videos.py --test"""
import html, re, sys, urllib.request
import xml.etree.ElementTree as ET

FEED = 'https://www.youtube.com/feeds/videos.xml?channel_id=UCvqkjjKmvQCXPRjoklhrNWw'  # @buildsByYD
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015'}
COUNT = 3


def cards(xml):
    out = []
    for e in ET.fromstring(xml).findall('a:entry', NS)[:COUNT]:
        vid, title = e.findtext('yt:videoId', '', NS), html.escape(e.findtext('a:title', '', NS))
        if re.fullmatch(r'[\w-]{11}', vid) and title:
            out.append(f'      <a class="vid" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">'
                       f'<img src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" alt="" width="320" height="180" loading="lazy"><b>{title}</b></a>')
    return out


def fill(page, items):
    new, n = re.subn(r'(<!-- videos:start[^>]*-->).*?( *<!-- videos:end -->)',
                     lambda m: m[1] + '\n' + '\n'.join(items) + '\n' + m[2], page, flags=re.S)
    if n != 1:
        raise SystemExit('videos markers not found in apps/index.html')
    return new


if '--test' in sys.argv:
    x = ('<feed xmlns="http://www.w3.org/2005/Atom" xmlns:yt="http://www.youtube.com/xml/schemas/2015">'
         '<entry><yt:videoId>abcdefghijk</yt:videoId><title>A &amp; &lt;b&gt;</title></entry>'
         '<entry><yt:videoId>"bad</yt:videoId><title>x</title></entry></feed>')
    c = cards(x)
    assert len(c) == 1 and 'A &amp; &lt;b&gt;' in c[0]
    p = fill('a<!-- videos:start -->old<!-- videos:end -->b', c)
    assert 'old' not in p and p == fill(p, c)
    print('ok')
else:
    items = cards(urllib.request.urlopen(FEED, timeout=30).read())
    if not items:
        raise SystemExit('no videos in the feed, page left as it is')
    with open('apps/index.html', encoding='utf-8', newline='') as f:
        page = f.read()
    with open('apps/index.html', 'w', encoding='utf-8', newline='') as f:
        f.write(fill(page, items))
