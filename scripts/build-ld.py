#!/usr/bin/env python3
"""一覧ページ (index.html) の構造化データ (JSON-LD) を apps.json から作り直す。
  python3 scripts/build-ld.py
index.html の <!-- ld:start --> と <!-- ld:end --> の間を書き換える。scripts/publish.sh が公開の前に呼ぶ。
料金 (offers) と評価は入れない: 料金はアプリごとに違い、ここに書くと App Store とずれるため。"""
import json, os, re

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
base = 'https://tetra2585.com/apps/'
data = json.load(open(os.path.join(root, 'apps.json'), encoding='utf-8'))
items = []
for i, app in enumerate(data['apps']):
    t = app.get('en') or app.get('ja')
    store = 'https://apps.apple.com/app/id' + app['storeId']
    page = app.get('page', {}).get('href')
    items.append({
        '@type': 'ListItem', 'position': i + 1,
        'item': {
            '@type': 'MobileApplication',
            'name': app['name'],
            'description': t['tagline'] + '. ' + t['desc'],
            'operatingSystem': 'iOS',
            'applicationCategory': 'MobileApplication',
            'url': base + page if page else store,
            'installUrl': store,
            'image': base + app['icon'],
        },
    })
ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'tetra2585 iPhone apps', 'url': base, 'itemListElement': items}
block = '<!-- ld:start -->\n<script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False, indent=1).replace('</', '<\\/') + '\n</script>\n<!-- ld:end -->'
path = os.path.join(root, 'index.html')
html = open(path, encoding='utf-8').read()
new, n = re.subn(r'<!-- ld:start -->.*?<!-- ld:end -->', lambda m: block, html, flags=re.S)
assert n == 1, 'index.html に <!-- ld:start --> … <!-- ld:end --> がありません'
if new != html:
    open(path, 'w', encoding='utf-8').write(new)
    print('index.html の構造化データを更新しました')
