#!/usr/bin/env python3
"""Make the review/preview copy of the homepage from the live one.

The live page (unraveling-homepage.html) marks everything that mentions
memberships, VIP or pricing-plans between <!--M:START--> and <!--M:END-->.
This script removes those parts and writes unraveling-homepage-preview.html,
the version used on the hidden review page for Riot / TCGplayer.

    python3 homepage/tools/build_preview.py           # rewrite the preview file
    python3 homepage/tools/build_preview.py --check   # fail if the preview is out of date
"""
import re, sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent.parent
LIVE = HERE / 'unraveling-homepage.html'
PREVIEW = HERE / 'unraveling-homepage-preview.html'


def make_preview(html: str) -> str:
    # parts in the middle of a sentence: remove them and nothing else
    html = re.sub(r'(?<=\S)<!--M:START-->.*?<!--M:END-->(?=[^\n])', '', html, flags=re.S)
    # whole blocks on their own lines
    html = re.sub(r'\s*<!--M:START-->.*?<!--M:END-->\n?', '\n', html, flags=re.S)
    return html


if __name__ == '__main__':
    built = make_preview(LIVE.read_text(encoding='utf-8'))
    if '--check' in sys.argv:
        if built != PREVIEW.read_text(encoding='utf-8'):
            sys.exit('The preview homepage is out of date. Run: python3 homepage/tools/build_preview.py')
        print('Preview homepage is up to date.')
    else:
        PREVIEW.write_text(built, encoding='utf-8')
        print('Wrote', PREVIEW.name, len(built), 'bytes')
