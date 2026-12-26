#!/usr/bin/env python3
"""マイクロSaaS (小さな業務ソフト) のページを作る。
  python3 scripts/build-saas.py
saas.json から、公開用のリポジトリ handoff/site/ の中に次の 2 種類を作り直す。
  saas/index.html                    商品の一覧                          https://tetra2585.com/saas/
  saas/<id>/tokushoho/index.html     商品ごとの特定商取引法に基づく表記   https://tetra2585.com/saas/<id>/tokushoho/
  business/index.html               法人向けサービスの一覧 (business)     https://tetra2585.com/business/
  saas/sender/index.html            営業メールの差出人情報 (mail_sender)  https://tetra2585.com/saas/sender/
商品を足すとき: saas.json の products に 1 つ足す → このスクリプト → handoff/site/sitemap.xml に 2 行。
事業者の欄 (販売事業者〜メールアドレス) は seller に 1 回だけ書き、全商品で使い回す。商品側の legal に同じ見出しを書けば、その商品だけ入れ替わる。
値に〔未定〕が残っているページは、下書きの帯が出て、検索に載らない印 (noindex) が付く。
価格・納期・返金の条件は、決まったことだけを書く (推測で足さない)。自宅住所と個人の電話番号は載せない。
作ったページは手で直さない (作り直すと消える)。公開は handoff/site で git commit と git push (オーナーの OK のあと)。"""
import html, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'handoff', 'site', 'saas')
SITE = 'https://tetra2585.com/saas/'
TBD = '〔未定〕'
e = lambda s: html.escape(s, quote=True)

def rich(s):
    """文中のメールアドレスをリンクにする"""
    return re.sub(r'[\w.+-]+@[\w-]+(\.[\w-]+)+', lambda m: '<a href="mailto:%s">%s</a>' % (m.group(0), m.group(0)), e(s))

def cell(v):
    if isinstance(v, list): return ''.join('<p>%s</p>' % rich(x) for x in v)
    if v == TBD: return '<mark>%s</mark>' % e(v)
    return rich(v)

CSS = r'''
  /* 01 工房の星 (法人向けの駅) と同じ約束: 青い設計図の上に、白い仕様書の紙。読みやすさを優先し、動きは付けない */
  :root { --space: #0D1A54; --blue: #1D3C8F; --blue-d: #142C6E; --brass: #F4B740; --paper: #F7F4EA; --ink: #14203F; --mut: #46506B; --rule: rgba(20, 32, 63, .28); --fill: rgba(29, 60, 143, .06);
    --font: "Zen Kaku Gothic New", -apple-system, "Hiragino Sans", sans-serif; --disp: "Shippori Mincho B1", "Hiragino Mincho ProN", serif; }
  * { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  body { margin: 0; color: #fff; font-family: var(--font); font-weight: 500; line-height: 1.85; -webkit-font-smoothing: antialiased;
    background-color: var(--blue); background-image: linear-gradient(rgba(255, 255, 255, .22) 1px, transparent 1px), linear-gradient(90deg, rgba(255, 255, 255, .22) 1px, transparent 1px), linear-gradient(rgba(255, 255, 255, .09) 1px, transparent 1px), linear-gradient(90deg, rgba(255, 255, 255, .09) 1px, transparent 1px); background-size: 110px 110px, 110px 110px, 22px 22px, 22px 22px; }
  a { color: inherit; text-underline-offset: 4px; }
  a:focus-visible { outline: 2px solid var(--brass); outline-offset: 3px; }
  p { margin: 0; }
  .wrap { width: 100%; max-width: 760px; margin: 0 auto; padding: 0 18px; }
  .bar { display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: max(14px, env(safe-area-inset-top)) 18px 14px; background: var(--space); }
  .brand { display: flex; align-items: center; gap: 8px; font-family: var(--disp); font-weight: 800; font-size: 17px; letter-spacing: .06em; text-decoration: none; }
  .tri { display: inline-block; width: 12px; height: 11px; background: var(--brass); clip-path: polygon(50% 0, 100% 100%, 0 100%); flex: none; }
  .back { min-height: 36px; display: inline-flex; align-items: center; padding: 0 14px; border: 1.5px solid #fff; font-weight: 700; font-size: 13px; text-decoration: none; }
  .head { padding: clamp(34px, 7vw, 60px) 0 clamp(26px, 5vw, 40px); }
  .head .of { font-size: 14px; font-weight: 700; color: var(--brass); }
  h1 { margin: 6px 0 0; font-family: var(--disp); font-weight: 800; font-size: clamp(27px, 6vw, 40px); line-height: 1.35; letter-spacing: .02em; word-break: auto-phrase; }
  .head .lead { margin-top: 14px; max-width: 34em; color: rgba(255, 255, 255, .88); }
  .draft { margin: 0 0 18px; padding: 12px 16px; background: var(--brass); color: var(--ink); font-weight: 700; font-size: 14.5px; }
  /* 白い仕様書の紙 */
  .sheet { background: var(--paper); color: var(--ink); padding: clamp(22px, 5vw, 40px); box-shadow: 0 10px 0 var(--blue-d); margin-bottom: 34px; }
  .sheet h2 { margin: 0; font-family: var(--disp); font-weight: 800; font-size: clamp(22px, 4.6vw, 28px); line-height: 1.4; }
  .sheet .sum { margin-top: 10px; max-width: 36em; }
  dl { margin: 22px 0 0; display: grid; grid-template-columns: minmax(8.5em, auto) 1fr; border: 1.5px solid var(--rule); }
  dt, dd { margin: 0; padding: 13px 16px; border-top: 1px solid var(--rule); font-size: 15.5px; }
  dt { color: var(--mut); font-weight: 700; background: var(--fill); max-width: 13em; }
  dt:first-of-type, dd:first-of-type { border-top: 0; }
  dd p + p { margin-top: 6px; }
  dd a, .sheet .more a { text-decoration: underline; text-decoration-color: var(--blue); }
  mark { background: var(--brass); color: var(--ink); padding: 1px 6px; font-weight: 700; }
  .sheet .more a.buy { flex: 0 0 100%; box-sizing: border-box; display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 14px 20px; margin-bottom: 8px; background: var(--blue); color: #fff; text-decoration: none; border-radius: 4px; font-size: 17px; }
  .sheet .more a.buy small { font-size: 12px; font-weight: 500; opacity: .85; }
  .sheet .more a.buy:hover { filter: brightness(1.15); }
  @media (min-width: 640px) { .sheet .more a.buy { flex: 0 0 auto; min-width: 280px; margin-right: 100%; } }
  .more { margin-top: 20px; display: flex; flex-wrap: wrap; gap: 8px 24px; font-weight: 700; font-size: 15px; }
  .tag { display: inline-block; margin-left: 12px; padding: 1px 9px; border: 1.5px solid var(--blue); color: var(--blue); font-family: var(--font); font-size: 12.5px; font-weight: 700; vertical-align: 4px; }
  .kids { list-style: none; margin: 20px 0 0; padding: 0; border: 1.5px solid var(--rule); }
  .kids li + li { border-top: 1px solid var(--rule); }
  .kids a { display: block; padding: 13px 16px; text-decoration: none; background: var(--fill); }
  .kids b { display: block; font-size: 16.5px; text-decoration: underline; text-decoration-color: var(--blue); text-underline-offset: 4px; }
  .kids span { display: block; font-size: 14.5px; color: var(--mut); }
  .note { margin-top: 18px; font-size: 14px; color: var(--mut); }
  @media (max-width: 519px) { dl { grid-template-columns: 1fr; } dt { max-width: none; padding-bottom: 2px; background: none; font-size: 13.5px; } dd { border-top: 0; padding-top: 0; } }
  footer { padding: 6px 18px 44px; font-size: 13.5px; color: rgba(255, 255, 255, .85); }
  footer nav { display: flex; flex-wrap: wrap; gap: 6px 20px; margin-bottom: 10px; font-weight: 700; }
'''

def page(path, title, desc, url, draft, body):
    out = ['<!doctype html>', '<html lang="ja">', '<head>', '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        '<title>%s</title>' % e(title), '<meta name="description" content="%s">' % e(desc),
        '<meta name="robots" content="noindex">' if draft else '', '<meta name="theme-color" content="#0D1A54">',
        '<link rel="canonical" href="%s">' % url,
        '<meta property="og:type" content="website">', '<meta property="og:title" content="%s">' % e(title),
        '<meta property="og:description" content="%s">' % e(desc), '<meta property="og:url" content="%s">' % url,
        '<link rel="preconnect" href="https://fonts.googleapis.com">', '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@800&family=Zen+Kaku+Gothic+New:wght@500;700&display=swap" rel="stylesheet">',
        '<!-- scripts/build-saas.py が saas.json から作る。このファイルは手で直さない -->',
        '<style>' + CSS + '</style>', '</head>', '<body>',
        '<header class="bar"><a class="brand" href="/"><i class="tri"></i>tetra2585</a><a class="back" href="/saas/">業務ソフトの一覧</a></header>',
        '<main class="wrap">'] + body + ['</main>',
        '<footer><div class="wrap">', '  <nav><a href="/business/">法人向けサービス</a><a href="/saas/">業務ソフトの一覧</a><a href="/">tetra2585.com</a></nav>',
        '  <div>© 2026 tetra2585</div>', '</div></footer>', '</body>', '</html>', '']
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write('\n'.join(x for x in out if x != ''))

def has_tbd(rows): return any(TBD in json.dumps(v, ensure_ascii=False) for _, v in rows)
DRAFT = '<p class="draft">下書きです。%s の項目が決まるまで、このページは公開しません。</p>' % TBD

data = json.load(open(os.path.join(ROOT, 'saas.json'), encoding='utf-8'))
cards, drafts = [], []
for p in data['products']:
    # 事業者の欄 (共通) のあとに商品の欄。商品側に同じ見出しがあれば、そちらを使う
    own = dict((k, v) for k, v in p['legal'])
    rows = [(k, own.get(k, v)) for k, v in data['seller'].items()] + [(k, v) for k, v in p['legal'] if k not in data['seller']]
    draft = has_tbd(rows)
    if draft: drafts.append(p['id'])
    url = SITE + p['id'] + '/tokushoho/'
    body = ['<div class="head">', '  <p class="of">%s</p>' % e(p['name']), '  <h1>特定商取引法に基づく表記</h1>', '</div>',
        DRAFT if draft else '', '<section class="sheet">', '  <dl style="margin-top:0">']
    body += ['    <dt>%s</dt><dd>%s</dd>' % (e(k), cell(v)) for k, v in rows]
    body += ['  </dl>', '</section>']
    page(os.path.join(p['id'], 'tokushoho', 'index.html'), '特定商取引法に基づく表記 | %s' % p['name'],
         '%s の特定商取引法に基づく表記です。販売価格、お支払い、引渡し、返品・返金の条件を記載しています。' % p['name'], url, draft, body)
    cards += ['<section class="sheet" id="%s">' % e(p['id']), '  <h2>%s</h2>' % e(p['name']), '  <p class="sum">%s</p>' % rich(p['summary']), '  <dl>']
    cards += ['    <dt>%s</dt><dd>%s</dd>' % (e(k), cell(v)) for k, v in p['card']]
    cards += ['  </dl>', '  <p class="more">',
        ('    <a class="buy" href="%s" rel="noopener">購入する<small>Stripe の支払いページへ</small></a>' % e(p['buy'])) if p.get('buy') else '',
        '    <a href="%s/tokushoho/">特定商取引法に基づく表記</a>' % e(p['id']),
        '    <a href="mailto:%s">お問い合わせ</a>' % e(data['seller']['メールアドレス']), '  </p>', '</section>']
any_draft = bool(drafts)
body = ['<div class="head">', '  <p class="of">tetra2585 のマイクロSaaS</p>', '  <h1>小さな業務ソフト</h1>',
    '  <p class="lead">ひとつの仕事のための、小さなソフトを販売しています。</p>', '</div>',
    DRAFT if any_draft else ''] + cards
page('index.html', '小さな業務ソフト（マイクロSaaS） | tetra2585', 'tetra2585 が販売している、ひとつの仕事のための小さな業務ソフトの一覧です。', SITE, any_draft, body)
# 法人向けサービスの一覧 (01 の駅の行き先)。サービスを足すときは saas.json の business に 1 つ足す。products が true のサービスには、商品が並ぶ
if data.get('business'):
    body = ['<div class="head">', '  <p class="of">01 工房の星</p>', '  <h1>法人向けサービス</h1>',
        '  <p class="lead">tetra2585 が法人向けにご案内しているサービスの一覧です。</p>', '</div>']
    for s in data['business']:
        body += ['<section class="sheet">', '  <h2>%s%s</h2>' % (e(s['name']), ('<span class="tag">%s</span>' % e(s['status'])) if s.get('status') else ''), '  <p class="sum">%s</p>' % rich(s['summary'])]
        if s.get('products'):
            body += ['  <ul class="kids">'] + ['    <li><a href="/saas/#%s"><b>%s</b><span>%s</span></a></li>' % (e(p['id']), e(p['name']), e(p['summary'])) for p in data['products']] + ['  </ul>']
        body += ['  <p class="more"><a href="%s">%s</a></p>' % (e(s['href']), e(s['link']))] if s.get('href') else []   # href がないサービス (開発中など) は、リンクを出さない
        body += ['</section>']
    page(os.path.join('..', 'business', 'index.html'), '法人向けサービス | tetra2585', 'tetra2585 の法人向けサービスの一覧です。採用コンテンツ制作と、小さな業務ソフトの販売をご案内しています。', 'https://tetra2585.com/business/', False, body)
    print('作りました: business/index.html (法人向けサービスの一覧)')
# 営業メールの署名からリンクする、差出人情報のページ (特定電子メール法の表示)。一覧からはリンクせず、検索にも載せない
if data.get('mail_sender'):
    body = ['<div class="head">', '  <p class="of">tetra2585 からのメールについて</p>', '  <h1>差出人情報</h1>',
        '  <p class="lead">tetra2585 がお送りするご案内メールの、差出人と連絡先です。</p>', '</div>',
        '<section class="sheet">', '  <dl style="margin-top:0">']
    body += ['    <dt>%s</dt><dd>%s</dd>' % (e(k), cell(v)) for k, v in data['mail_sender']]
    body += ['  </dl>', '</section>']
    page(os.path.join('sender', 'index.html'), '差出人情報 | tetra2585', 'tetra2585 がお送りするメールの差出人、住所、連絡先、配信停止の方法です。', SITE + 'sender/', True, body)
    print('作りました: saas/sender/index.html (差出人情報)')
print('作りました: saas/index.html と、表記ページ %d 枚' % len(data['products']))
if drafts: print('〔未定〕が残っています (下書きの帯が出ます):', ', '.join(drafts))
