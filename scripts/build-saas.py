#!/usr/bin/env python3
"""マイクロSaaS (小さな業務ソフト) のページを作る。
  python3 scripts/build-saas.py
saas.json から、公開用のリポジトリ handoff/site/ の中に次のページを作り直す。
  saas/index.html                    商品の一覧 (名前・一言・価格だけ)    https://tetra2585.com/saas/
  saas/<id>/index.html               商品のページ (説明と購入ボタン)      https://tetra2585.com/saas/<id>/
  saas/<id>/tokushoho/index.html     商品ごとの特定商取引法に基づく表記   https://tetra2585.com/saas/<id>/tokushoho/
  business/index.html               法人向けサービスの一覧 (business)     https://tetra2585.com/business/
  saas/sender/index.html            営業メールの差出人情報 (mail_sender)  https://tetra2585.com/saas/sender/
商品を足すとき: saas.json の products に 1 つ足す → このスクリプト → handoff/site/sitemap.xml に 4 行 (商品のページと表記、日本語と英語)。
事業者の欄 (販売事業者〜メールアドレス) は seller に 1 回だけ書き、全商品で使い回す。商品側の legal に同じ見出しを書けば、その商品だけ入れ替わる。
値に〔未定〕が残っているページは、下書きの帯が出て、検索に載らない印 (noindex) が付く。
価格・納期・返金の条件は、決まったことだけを書く (推測で足さない)。自宅住所と個人の電話番号は載せない。
英語のページは、同じ場所の en/ に作る (saas.json の en。差出人情報は日本語だけ)。日本語と英語は hreflang と、ヘッダーの切り替えリンクでつなぐ。
作ったページは手で直さない (作り直すと消える)。公開は handoff/site で git commit と git push (オーナーの OK のあと)。"""
import html, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'handoff', 'site')
SITE = 'https://tetra2585.com'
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
  .bar .r { display: flex; align-items: center; gap: 14px; }
  .bar .sw { font-size: 13px; font-weight: 700; text-shadow: 0 1px 8px rgba(13, 26, 84, .9); }
  .back { min-height: 36px; display: inline-flex; align-items: center; padding: 0 14px; border: 1.5px solid #fff; font-weight: 700; font-size: 13px; text-decoration: none; }
  .head { padding: clamp(34px, 7vw, 60px) 0 clamp(26px, 5vw, 40px); }
  .head .of { font-size: 14px; font-weight: 700; color: var(--brass); }
  .tr { margin-top: 12px; font-size: 13.5px; color: rgba(255, 255, 255, .85); }
  h1 { margin: 6px 0 0; font-family: var(--disp); font-weight: 800; font-size: clamp(27px, 6vw, 40px); line-height: 1.35; letter-spacing: .02em; word-break: auto-phrase; }
  .head .lead { margin-top: 14px; max-width: 34em; color: rgba(255, 255, 255, .88); }
  .draft { margin: 0 0 18px; padding: 12px 16px; background: var(--brass); color: var(--ink); font-weight: 700; font-size: 14.5px; }
  /* 白い仕様書の紙 */
  .sheet { background: var(--paper); color: var(--ink); padding: clamp(22px, 5vw, 40px); box-shadow: 0 10px 0 var(--blue-d); margin-bottom: 34px; }
  .sheet h2 { margin: 0; font-family: var(--disp); font-weight: 800; font-size: clamp(22px, 4.6vw, 28px); line-height: 1.4; }
  .sheet .sum { margin-top: 10px; max-width: 36em; }
  .sheet .sum + .sum { margin-top: 6px; }
  .sheet > .sum:first-child { margin-top: 0; }
  .sheet .price { margin-top: 10px; font-weight: 700; }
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
  /* お試し版のボタン (saas/<id>/try/index.html を置いた商品だけ)。上の紹介文の下と、購入ボタンの隣に出す */
  .sheet .more .acts { flex: 0 0 100%; display: flex; flex-wrap: wrap; gap: 8px 12px; margin-bottom: 8px; }
  .sheet .more .acts a.buy { margin: 0; }
  .sheet .more a.try { flex: 0 0 100%; box-sizing: border-box; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; padding: 12px 20px; background: #fff; color: var(--blue); border: 2px solid var(--blue); text-decoration: none; border-radius: 4px; font-size: 17px; }
  .sheet .more a.try small { font-size: 12px; font-weight: 500; color: var(--mut); }
  .sheet .more a.try:hover { background: var(--fill); }
  @media (min-width: 640px) { .sheet .more a.try { flex: 0 0 auto; min-width: 280px; } }
  /* できること・できないこと (商品に features / limits があるときだけ) */
  .sheet h3 { margin: 28px 0 0; font-family: var(--disp); font-weight: 800; font-size: 19px; line-height: 1.5; }
  .sheet ul { margin: 8px 0 0; padding: 0; list-style: none; }
  .sheet li { padding: 11px 0; border-top: 1px solid var(--rule); font-size: 15.5px; }
  .sheet li:first-child { border-top: 0; }
  .sheet .can b { display: block; }
  .sheet .lim { margin-top: 28px; padding: 16px 18px 8px; border: 2px solid var(--ink); background: #fff; }
  .sheet .lim h3 { margin-top: 0; }
  .more { margin-top: 20px; display: flex; flex-wrap: wrap; gap: 8px 24px; font-weight: 700; font-size: 15px; }
  /* 工房の作業台 (法人向けサービスの一覧)。段 = サービス、白い札 = 商品。開発中の段は、塗らずに薄く見せる */
  .bench { list-style: none; margin: 0 0 40px; padding: 0; border: 1.5px solid #fff; }
  .bench > li { display: grid; grid-template-columns: 58px 1fr; background: var(--blue-d); border-top: 1.5px solid rgba(255, 255, 255, .4); }
  .bench > li:first-child { border-top: 0; }
  .bench .n { padding-top: 16px; text-align: center; border-right: 1.5px solid rgba(255, 255, 255, .4); font-family: var(--disp); font-weight: 800; font-size: 25px; line-height: 1.4; color: var(--brass); }
  .bench .b { min-width: 0; padding: 18px 18px 22px; }
  .bench h2 { margin: 0; font-family: var(--disp); font-weight: 800; font-size: clamp(21px, 4.8vw, 27px); line-height: 1.4; }
  .bench .sum { margin-top: 6px; max-width: 34em; font-size: 15px; color: rgba(255, 255, 255, .88); }
  .bench .tag { display: inline-block; margin-left: 12px; padding: 1px 9px; border: 1.5px dashed var(--brass); color: var(--brass); font-family: var(--font); font-size: 12.5px; font-weight: 700; vertical-align: 4px; }
  .bench > li.wip { background: none; }
  .bench > li.wip .n { color: rgba(255, 255, 255, .55); border-right-style: dashed; }
  .bench > li.wip h2, .bench > li.wip .sum { color: rgba(255, 255, 255, .7); }
  .card { margin-top: 16px; padding: 16px 18px 18px; background: var(--paper); color: var(--ink); box-shadow: 0 7px 0 var(--space); }
  .card h3 { margin: 0; font-family: var(--disp); font-weight: 800; font-size: 20px; line-height: 1.45; }
  .card p { font-size: 14.5px; color: var(--mut); }
  .card .price { margin-top: 8px; font-weight: 700; color: var(--ink); }
  .card .go { display: inline-block; margin-top: 12px; padding: 9px 20px; background: var(--blue); color: #fff; font-weight: 700; font-size: 14.5px; text-decoration: none; }
  .card .go:hover { filter: brightness(1.15); }
  .bench .all { display: inline-block; margin-top: 18px; font-weight: 700; font-size: 14.5px; }
  @media (min-width: 640px) { .bench > li { grid-template-columns: 76px 1fr; } .bench .b { padding: 22px 26px 28px; } }
  /* 冒頭の立体の駅 (法人向けサービスの一覧だけ)。立体を開けたときだけ html.has3d が付き、ヘッダーが場面の上に重なる。開けないときは、何も出さない */
  .top3d { display: none; position: relative; background: linear-gradient(180deg, var(--space) 0, var(--space) 58%, rgba(13, 26, 84, 0) 100%); }
  .has3d .top3d { display: block; }
  .p3d { display: block; width: 100%; height: clamp(320px, 88vw, 580px); touch-action: pan-y; -webkit-mask: linear-gradient(#000 68%, transparent); mask: linear-gradient(#000 68%, transparent); }
  .has3d .bar { position: absolute; left: 0; right: 0; top: 0; z-index: 5; background: none; }
  .has3d .back { background: rgba(13, 26, 84, .6); }
  .arrive { position: absolute; left: 18px; top: calc(max(14px, env(safe-area-inset-top)) + 52px); z-index: 2; display: flex; align-items: center; gap: 8px; max-width: calc(100% - 36px); padding: 4px 12px; background: rgba(13, 26, 84, .7); border: 1px solid rgba(255, 255, 255, .3); font-size: 12.5px; white-space: nowrap; }
  .arrive i { flex: none; width: 8px; height: 8px; border-radius: 50%; background: var(--brass); }
  .arrive span { overflow: hidden; text-overflow: ellipsis; }
  .has3d .head { position: relative; z-index: 2; margin-top: clamp(-130px, -20vw, -70px); text-shadow: 0 2px 14px rgba(13, 26, 84, .9); }
  .note { margin-top: 18px; font-size: 14px; color: var(--mut); }
  @media (max-width: 519px) { dl { grid-template-columns: 1fr; } dt { max-width: none; padding-bottom: 2px; background: none; font-size: 13.5px; } dd { border-top: 0; padding-top: 0; } }
  footer { padding: 6px 18px 44px; font-size: 13.5px; color: rgba(255, 255, 255, .85); }
  footer nav { display: flex; flex-wrap: wrap; gap: 6px 20px; margin-bottom: 10px; font-weight: 700; }
'''

# 言葉ごとの、部品の文。pre は URL の後ろに付く部分 (英語は en/)
L = {
 'ja': dict(pre='', other='en', sw='English', back='業務ソフトの一覧', biz='法人向けサービス', all='業務ソフトの一覧', made='scripts/build-saas.py が saas.json から作る。このファイルは手で直さない',
    scene='星空の駅に、列車が到着する立体の場面', draft='下書きです。%s の項目が決まるまで、このページは公開しません。' % TBD,
    legal='特定商取引法に基づく表記', legal_desc='%s の特定商取引法に基づく表記です。販売価格、お支払い、引渡し、返品・返金の条件を記載しています。', tr='',
    buy='購入する', buy_sub='Stripe の支払いページへ', try_='登録なしで試す', try_sub='お試し版を開きます', ask='お問い合わせ',
    saas_of='tetra2585 のマイクロSaaS', saas_h1='小さな業務ソフト', saas_lead='ひとつの仕事のための、小さなソフトを販売しています。', saas_title='小さな業務ソフト（マイクロSaaS） | tetra2585', saas_desc='tetra2585 が販売している、ひとつの仕事のための小さな業務ソフトの一覧です。',
    biz_of='01 工房の星', biz_lead='tetra2585 が法人向けにご案内しているサービスの一覧です。', biz_title='法人向けサービス | tetra2585', biz_desc='tetra2585 の法人向けサービスの一覧です。採用コンテンツ制作と、小さな業務ソフトの販売をご案内しています。',
    can='できること', cannot='できないこと（ご購入の前にお読みください）',
    more='くわしく見る', nums='一二三四五六七八九十', price='価格'),
 'en': dict(pre='en/', other='ja', sw='日本語', back='All software', biz='Business Services', all='All software', made='Built by scripts/build-saas.py from saas.json. Do not edit this file by hand',
    scene='A 3D scene of a train arriving at a station in a starry sky', draft='Draft. This page stays unpublished until the items marked %s are decided.' % TBD,
    legal='Legal Notice (Act on Specified Commercial Transactions)', legal_desc='Legal notice for %s under Japan\'s Act on Specified Commercial Transactions: price, payment, delivery, and return and refund terms.', tr='This is an English translation of the Japanese page.',
    buy='Buy', buy_sub='Opens the Stripe payment page', try_='Try without signing up', try_sub='Opens the trial version (Japanese only)', ask='Contact',
    saas_of='Micro-SaaS by tetra2585', saas_h1='Small Business Software', saas_lead='We sell small software, each made for one job.', saas_title='Small Business Software (Micro-SaaS) | tetra2585', saas_desc='Small business software sold by tetra2585, each made for one job.',
    biz_of='01 The Workshop Star', biz_lead='Services tetra2585 offers to companies.', biz_title='Business Services | tetra2585', biz_desc='Business services from tetra2585: recruitment content and small business software.',
    can='What it does', cannot='What it does not do (please read before you buy)',
    more='See details', nums='123456789', price='Price'),
}

def page(lang, path, title, desc, draft, body, hero3d=False, alt=True):
    """path は、言葉の部分を除いた場所 ('/saas/' など)。alt が False のページは、もう片方の言葉がない"""
    T = L[lang]; here = path + T['pre']; there = path + L[T['other']]['pre']; url = SITE + here
    out = ['<!doctype html>', '<html lang="%s">' % lang, '<head>', '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        '<title>%s</title>' % e(title), '<meta name="description" content="%s">' % e(desc),
        '<meta name="robots" content="noindex">' if draft else '', '<meta name="theme-color" content="#0D1A54">',
        '<link rel="canonical" href="%s">' % url]
    if alt: out += ['<link rel="alternate" hreflang="ja" href="%s">' % (SITE + path), '<link rel="alternate" hreflang="en" href="%s">' % (SITE + path + 'en/'), '<link rel="alternate" hreflang="x-default" href="%s">' % (SITE + path)]
    out += ['<meta property="og:type" content="website">', '<meta property="og:title" content="%s">' % e(title),
        '<meta property="og:description" content="%s">' % e(desc), '<meta property="og:url" content="%s">' % url,
        '<link rel="preconnect" href="https://fonts.googleapis.com">', '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@800&family=Zen+Kaku+Gothic+New:wght@500;700&display=swap" rel="stylesheet">',
        '<!-- %s -->' % T['made'],
        '<style>' + CSS + '</style>', IMPORTMAP if hero3d else '', '</head>', '<body>',
        '<header class="bar"><a class="brand" href="/"><i class="tri"></i>tetra2585</a><span class="r">%s<a class="back" href="/saas/%s">%s</a></span></header>' % (
            ('<a class="sw" href="%s" lang="%s" hreflang="%s">%s</a>' % (there, T['other'], T['other'], T['sw'])) if alt else '', T['pre'], T['back']),
        (HERO3D % e(T['scene'])) if hero3d else '', '<main class="wrap">'] + body + ['</main>',
        '<footer><div class="wrap">', '  <nav><a href="/business/%s">%s</a><a href="/saas/%s">%s</a><a href="/">tetra2585.com</a></nav>' % (T['pre'], T['biz'], T['pre'], T['all']),
        '  <div>© 2026 tetra2585</div>', '</div></footer>', (HERO3D_JS % lang) if hero3d else '', '</body>', '</html>', '']
    full = os.path.join(OUT, here.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write('\n'.join(x for x in out if x != ''))

# 冒頭の立体の駅 (トップ・/recruitment/ と同じ /js/line3d.js)。01 の駅に列車が着く場面だけを、枠の中で見せる
IMPORTMAP = '<script type="importmap">\n{ "imports": { "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js", "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/" } }\n</script>'
HERO3D = '<div class="top3d"><canvas id="x-gl" class="p3d" aria-label="%s"></canvas><p class="arrive"><i></i><span id="x-say"></span></p></div>'
HERO3D_JS = """<script type="module">
/* 立体が使えない端末、動きを減らす設定、?flat=1、読み込みの失敗のときは、場面を出さない (文字だけのページになる) */
var root = document.documentElement, ok = false;
try { var c = document.createElement('canvas'); ok = !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) {}
if (ok && !/[?&]flat=1/.test(location.search) && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  window.__tl3d = { mode: 'hero', stop: 0, far: 12, up: 2.4, lang: '%s' };   // 駅の看板と到着の文は、このページの言葉に固定する
  root.classList.add('has3d');
  import('/js/line3d.js').catch(function (e) { console.warn('3D を開けませんでした', e); root.classList.remove('has3d'); });
}
</script>"""

def paras(v): return v if isinstance(v, list) else [v]   # 紹介文は、1 つの文でも、段落の並びでもよい (札には short があればそれを使う)
def has_tbd(rows): return any(TBD in json.dumps(v, ensure_ascii=False) for _, v in rows)

data = json.load(open(os.path.join(ROOT, 'saas.json'), encoding='utf-8'))
mail = data['seller']['メールアドレス']
for lang in ('ja', 'en'):
    T = L[lang]; D = data if lang == 'ja' else dict(data, **data['en'])
    products = [p if lang == 'ja' else dict(p, **p['en']) for p in data['products']]
    DRAFT = '<p class="draft">%s</p>' % e(T['draft'])
    cards, drafts = [], []
    for p in products:
        # 事業者の欄 (共通) のあとに商品の欄。商品側に同じ見出しがあれば、そちらを使う
        own = dict((k, v) for k, v in p['legal'])
        rows = [(k, own.get(k, v)) for k, v in D['seller'].items()] + [(k, v) for k, v in p['legal'] if k not in D['seller']]
        draft = has_tbd(rows)
        if draft: drafts.append(p['id'])
        body = ['<div class="head">', '  <p class="of">%s</p>' % e(p['name']), '  <h1>%s</h1>' % e(T['legal']),
            ('  <p class="tr">%s</p>' % e(T['tr'])) if T['tr'] else '', '</div>',
            DRAFT if draft else '', '<section class="sheet">', '  <dl style="margin-top:0">']
        body += ['    <dt>%s</dt><dd>%s</dd>' % (e(k), cell(v)) for k, v in rows]
        body += ['  </dl>', '</section>']
        page(lang, '/saas/%s/tokushoho/' % p['id'], '%s | %s' % (T['legal'], p['name']), T['legal_desc'] % p['name'], draft, body)
        # 製品のページ: 詳しい説明、できること、できないこと、購入ボタン
        short = p.get('short') or ' '.join(paras(p['summary'])); price = dict(p['card']).get(T['price'])
        prod = ['<div class="head">', '  <p class="of">%s</p>' % e(T['saas_of']), '  <h1>%s</h1>' % e(p['name']), '</div>', DRAFT if draft else '', '<section class="sheet">']
        # お試し版は、saas/<id>/try/index.html を置いた商品だけ (日本語だけ。このスクリプトは中身を作らない)
        has_try = os.path.exists(os.path.join(OUT, 'saas', p['id'], 'try', 'index.html'))
        TRY = ('<a class="try" href="/saas/%s/try/">%s<small>%s</small></a>' % (e(p['id']), e(T['try_']), e(T['try_sub']))) if has_try else ''
        prod += ['  <p class="sum">%s</p>' % rich(x) for x in paras(p['summary'])]
        prod += ['  <p class="more">' + TRY + '</p>'] if has_try else []
        prod += ['  <dl>']
        prod += ['    <dt>%s</dt><dd>%s</dd>' % (e(k), cell(v)) for k, v in p['card']]
        prod += ['  </dl>']
        # 向いている・向いていない事業所など、見出しつきの箇条書き (あれば)。できることの前に出す
        for title, items in p.get('lists', []):
            prod += ['  <h3>%s</h3>' % e(title), '  <ul>'] + ['    <li>%s</li>' % rich(v) for v in items] + ['  </ul>']
        # できること・できないこと (あれば)。できないことは、購入ボタンのすぐ上に、枠で囲んで出す
        if p.get('features'):
            prod += ['  <h3>%s</h3>' % e(T['can']), '  <ul class="can">'] + ['    <li><b>%s</b>%s</li>' % (e(k), rich(v)) for k, v in p['features']] + ['  </ul>']
        if p.get('limits'):
            prod += ['  <div class="lim">', '    <h3>%s</h3>' % e(T['cannot']), '    <ul>'] + ['      <li>%s</li>' % rich(v) for v in p['limits']] + ['    </ul>', '  </div>']
        prod += ['  <p class="more">',
            '    <span class="acts">' if has_try else '',
            ('    <a class="buy" href="%s" rel="noopener">%s<small>%s</small></a>' % (e(p['buy']), e(T['buy']), e(T['buy_sub']))) if p.get('buy') else '',
            ('    ' + TRY + '</span>') if has_try else '',
            '    <a href="/saas/%s/tokushoho/%s">%s</a>' % (e(p['id']), T['pre'], e(T['legal'])),
            '    <a href="mailto:%s">%s</a>' % (e(mail), e(T['ask'])), '  </p>', '</section>']
        page(lang, '/saas/%s/' % p['id'], '%s | tetra2585' % p['name'], short, draft, prod)
        # 一覧の札: 名前、一言の紹介、価格、くわしく見る。id は、前の一覧の目印 (/saas/#<id>) を開いた人のために残す
        cards += ['<section class="sheet" id="%s">' % e(p['id']), '  <h2>%s</h2>' % e(p['name']), '  <p class="sum">%s</p>' % rich(short),
            ('  <p class="price">%s</p>' % e(price)) if price else '',
            '  <p class="more"><a class="buy" href="/saas/%s/%s">%s</a></p>' % (e(p['id']), T['pre'], e(T['more'])), '</section>']
    any_draft = bool(drafts)
    body = ['<div class="head">', '  <p class="of">%s</p>' % e(T['saas_of']), '  <h1>%s</h1>' % e(T['saas_h1']),
        '  <p class="lead">%s</p>' % e(T['saas_lead']), '</div>', DRAFT if any_draft else ''] + cards
    page(lang, '/saas/', T['saas_title'], T['saas_desc'], any_draft, body)
    # 法人向けサービスの一覧 (01 の駅の行き先)。サービスを足すときは saas.json の business (と en の business) に 1 つ足す。products が true のサービスには、商品が並ぶ
    body = ['<div class="head">', '  <p class="of">%s</p>' % e(T['biz_of']), '  <h1>%s</h1>' % e(T['biz']), '  <p class="lead">%s</p>' % e(T['biz_lead']), '</div>', '<ol class="bench">']
    for i, s in enumerate(D['business']):
        body += ['  <li%s><div class="n">%s</div><div class="b">' % (' class="wip"' if s.get('status') else '', T['nums'][i]),
            '    <h2>%s%s</h2>' % (e(s['name']), ('<span class="tag">%s</span>' % e(s['status'])) if s.get('status') else ''), '    <p class="sum">%s</p>' % rich(s['summary'])]
        if s.get('products'):
            for p in products:
                price = dict(p['card']).get(T['price'])
                body += ['    <div class="card">', '      <h3>%s</h3>' % e(p['name']), '      <p>%s</p>' % e(p.get('short') or ' '.join(paras(p['summary']))),
                    ('      <p class="price">%s</p>' % e(price)) if price else '', '      <a class="go" href="/saas/%s/%s">%s</a>' % (e(p['id']), T['pre'], e(T['more'])), '    </div>']
        body += ['    <a class="all" href="%s">%s</a>' % (e(s['href']), e(s['link']))] if s.get('href') else []   # href がないサービス (開発中など) は、リンクを出さない
        body += ['  </div></li>']
    body.append('</ol>')
    page(lang, '/business/', T['biz_title'], T['biz_desc'], False, body, hero3d=True)
    print('作りました (%s): 法人向けサービスの一覧、業務ソフトの一覧、表記ページ %d 枚' % (lang, len(products)))
    if drafts: print('〔未定〕が残っています (下書きの帯が出ます):', ', '.join(drafts))
# 営業メールの署名からリンクする、差出人情報のページ (特定電子メール法の表示)。日本語だけ。一覧からはリンクせず、検索にも載せない
if data.get('mail_sender'):
    body = ['<div class="head">', '  <p class="of">tetra2585 からのメールについて</p>', '  <h1>差出人情報</h1>',
        '  <p class="lead">tetra2585 がお送りするご案内メールの、差出人と連絡先です。</p>', '</div>',
        '<section class="sheet">', '  <dl style="margin-top:0">']
    body += ['    <dt>%s</dt><dd>%s</dd>' % (e(k), cell(v)) for k, v in data['mail_sender']]
    body += ['  </dl>', '</section>']
    page('ja', '/saas/sender/', '差出人情報 | tetra2585', 'tetra2585 がお送りするメールの差出人、住所、連絡先、配信停止の方法です。', True, body, alt=False)
    print('作りました: 差出人情報 (日本語だけ)')
