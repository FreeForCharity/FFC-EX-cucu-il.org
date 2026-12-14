#!/usr/bin/env python3
"""Idempotent fixes for the cucu-il.org static copy (run from the repo root).

The live site is WordPress/Divi. On a static host these pieces either break or do
nothing, so this script:
  - repoints the self-hosted Google Fonts stylesheet links, which the clone wrote one
    directory too deep (../fonts.googleapis.com from the root page), so every page
    fell back to Arial on github.io;
  - makes the few root-absolute /wp-content/ and /_ffc-assets/ references relative;
  - drops the WP Smush detector (it POSTs to /wp-admin/admin-ajax.php, a 405 here);
  - hides the WordPress search boxes and the comment forms, which need a server;
  - points the RSS links at a static feed.xml (written by this script) instead of
    the WordPress /feed/ endpoint;
  - adds the head metas the FFC smoke check expects (CSP, theme-color, Open Graph,
    Twitter card, manifest, referrer policy) to every cloned page.
"""
import html
import os
import re
import sys

ROOT = os.path.join(os.getcwd(), 'public')
SITE = 'https://cucu-il.org'
MARK = 'ffc-static-fixes'

CSP = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' https://www.youtube.com https://s.ytimg.com; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data: https:; "
    "font-src 'self' data:; "
    "media-src 'self' https:; "
    "frame-src 'self' data: https://www.youtube.com https://www.youtube-nocookie.com; "
    "connect-src 'self'; "
    "object-src 'none'; base-uri 'self'; form-action 'self'"
)

HIDE_CSS = (
    '<style id="%s">'
    '#et_top_search,.et_search_outer,.et_pb_search,.widget_search,.wp-block-search,'
    '#respond,.comment-respond,#et_mobile_nav_menu .et_search_outer{display:none!important}'
    '</style>' % MARK
)

POSTS = [
    ('List of 2026 Meetings', '2026/01/18/list-of-2026-meetings/', 'Sun, 18 Jan 2026 01:52:04 +0000',
     'Wednesday Feb 18th 6:30pm, Thursday Mar 12th 6:30pm, Wednesday Apr 15th 6:30pm, '
     'Thursday May 14th 6:30pm, Monday Jun 15th 6:30pm, Wednesday Jul 15th 6:30pm, '
     'Wednesday Aug 19th 6:30pm, Thursday Sep 10th 6:30pm, Wednesday Oct 14th 6:30pm, '
     'Thursday Nov 12th 6:30pm, Wednesday Dec 16th 6:30pm'),
    ('cucu yard sard 6/7/2025', '2025/06/08/cucu-yard-sard-6-7-2025/', 'Sun, 08 Jun 2025 01:51:17 +0000',
     'members were raising money for cucu’s outreach merch today! three houses in the network '
     'came together to share brunch and hang out while community members go through all the '
     'houses’ old stuff and pay whatever they felt the stuff was worth to them.'),
    ('First Post!', '2025/05/26/first-post/', 'Mon, 26 May 2025 16:02:46 +0000',
     'We’re working on adding content. Until then, here’s our mascot, a yellow-billed cuckoo.'),
]


def write_feed():
    items = ''.join(
        '<item><title>%s</title><link>%s/%s</link><guid>%s/%s</guid><pubDate>%s</pubDate>'
        '<description>%s</description></item>'
        % (html.escape(t), SITE, p, SITE, p, d, html.escape(x))
        for t, p, d, x in POSTS
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0"><channel><title>Co-ops United of Champaign Urbana</title>'
        '<link>%s/</link><description>CUCU serves primarily housing cooperatives in '
        'Champaign-Urbana with resources, best practices, and coordination.</description>'
        '<language>en-US</language>%s</channel></rss>\n' % (SITE, items)
    )
    with open(os.path.join(ROOT, 'feed.xml'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(xml)


def fix_page(path, rel_dir):
    with open(path, encoding='utf-8') as f:
        t = f.read()
    if '<html' not in t.lower()[:2000] or 'Mirrored from' in t[:400] and len(t) < 2000:
        return False  # httrack redirect stub
    up = '../' * (0 if rel_dir in ('', '.') else rel_dir.count('/') + 1)
    pre = up or './'
    o = t
    # 1. fonts: any number of ../ in front of the self-hosted Google Fonts folders
    t = re.sub(r'(["\'(])(?:\.\./|\./)*(fonts\.g(?:oogleapis|static)\.com/)', r'\1' + pre + r'\2', t)
    # 2. root-absolute local assets
    t = re.sub(r'(["\' ,])/(wp-content|wp-includes|_ffc-assets)/', r'\1' + pre + r'\2/', t)
    t = t.replace(pre + 'wp-content/uploads/2025/05/wabyellowbilledcuckoo-mkr-1-300x300.webp',
                  pre + '_ffc-assets/710fb02c0c983cdb.webp')
    # 3. Smush detector (posts to admin-ajax)
    t = re.sub(r'<script id="smush-detector-js-extra">.*?</script>\s*', '', t, flags=re.S)
    t = re.sub(r'<script id="smush-detector-js"[^>]*></script>\s*', '', t)
    # 4. RSS
    t = re.sub(r'href="((?:\.\./)*|\./)?feed/"', 'href="' + pre + 'feed.xml"', t)
    t = re.sub(r'href="[^"]*/(?:comments/)?feed/"', 'href="' + pre + 'feed.xml"', t)
    # 5. WordPress privacy text: the mirror turned the site address into "/"
    t = t.replace('Our website address is: /.', 'Our website address is: ' + SITE + '.')
    # 6. theme credits: the copy is no longer WordPress (same as 702's generic strip)
    t = re.sub(r'(<p id="footer-info">)Designed by <a href="https://www\.elegantthemes\.com/"[^>]*>Elegant Themes</a> \| Powered by <a href="https://www\.wordpress\.org/">WordPress</a>(</p>)', r'\1\2', t)
    # 7. head additions, once
    if MARK not in t:
        title = re.search(r'<title>([^<]*)</title>', t)
        title = title.group(1).strip() if title else 'Co-ops United of Champaign Urbana'
        canon = re.search(r'<link rel="canonical" href="([^"]+)"', t)
        url = canon.group(1) if canon else SITE + '/' + ('' if rel_dir in ('', '.') else rel_dir + '/')
        add = []
        if not re.search(r'http-equiv=["\']Content-Security-Policy', t, re.I):
            add.append('<meta http-equiv="Content-Security-Policy" content="%s" />' % CSP)
        if 'name="referrer"' not in t:
            add.append('<meta name="referrer" content="strict-origin-when-cross-origin" />')
        if 'name="theme-color"' not in t:
            add.append('<meta name="theme-color" content="#2ea3f2" />')
        if 'property="og:title"' not in t:
            add.append('<meta property="og:title" content="%s" />' % title)
            add.append('<meta property="og:type" content="website" />')
            add.append('<meta property="og:url" content="%s" />' % url)
        if 'name="twitter:card"' not in t:
            add.append('<meta name="twitter:card" content="summary" />')
        if 'rel="manifest"' not in t:
            add.append('<link rel="manifest" href="%smanifest.webmanifest" />' % pre)
        add.append(HIDE_CSS)
        t = re.sub(r'(<head[^>]*>)', lambda m: m.group(1) + '\n' + '\n'.join(add), t, count=1)
    if t != o:
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(t)
        return True
    return False


def main():
    write_feed()
    n = 0
    for d, _, files in os.walk(ROOT):
        rel = os.path.relpath(d, ROOT).replace(os.sep, '/')
        if rel.split('/')[0] in ('wp-content', 'wp-includes', '_ffc-assets', '_next') or 'fonts.g' in rel:
            continue
        if 'index.html' in files:
            n += fix_page(os.path.join(d, 'index.html'), '' if rel == '.' else rel)
    print('ffc-static-fixes: %d pages changed' % n)


if __name__ == '__main__':
    sys.exit(main())
