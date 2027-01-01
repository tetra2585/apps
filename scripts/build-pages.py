#!/usr/bin/env python3
"""アプリごとの紹介ページを、英語と日本語で作る (検索と AI 検索に読まれるためのページ)。
  python3 scripts/build-pages.py          pages/*.json から <id>/index.html (英語) と <id>/ja/index.html (日本語) を作り直す
  python3 scripts/build-pages.py --og     共有用の画像 assets/<id>-lp/og.jpg・og-ja.jpg も作り直す (Pillow が必要)

文章は pages/<id>.json に書く。英語が元で、日本語は "ja" の中に同じ名前の項目で書く (書いた項目だけ英語と入れ替わる)。
事実 (機能・料金・対応 iOS) は App Store のページを正とし、確認した日を json の "checked" に残す。
言葉のルール (日英とも): 「free / 無料」は "7-day free trial (yearly plan)"「7日間の無料トライアル（年額プラン）」のように、どのプランの体験かを添えて使う / 美容・医療の効果を言わない /
作った数字を使わない / あおらない / 他社アプリと比べない。金額は App Store とずれるので書かない。
ページを増やすとき: pages/<id>.json を足す → このスクリプト → apps.json の "page" → handoff/site/sitemap.xml に 1 行。
<id>/index.html と <id>/ja/index.html は手で直さない (作り直すと消える)。scripts/publish.sh が公開の前にこのスクリプトを呼ぶ。"""
import glob, html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# 公開前の下書きを別の場所に作るとき: TETRA_PAGES (json のフォルダ) と TETRA_OUT (出力先) を指定する。指定がなければ、いつもの場所
PAGES_ENV, OUT_ENV = os.environ.get('TETRA_PAGES'), os.environ.get('TETRA_OUT')
import pages_v2 as V2   # 新しいデザイン (json に "design": 2 と書いたアプリだけ)

# ページの決まった言葉 (アプリによらない部分)
T = {
 'en': {'crumbApps': 'iPhone apps', 'kind': 'iPhone app', 'cta': 'View on the App Store', 'how': 'How it works', 'features': 'Main features',
        'privacy': 'Privacy', 'pricing': 'Pricing', 'faq': 'Questions and answers',
        'readPolicy': 'Read the full <a href="%s" rel="noopener">Privacy Policy</a>.', 'seeTerms': 'See the <a href="%s" rel="noopener">Terms of Use</a>.',
        'support': '%s support', 'policy': 'Privacy Policy', 'terms': 'Terms of Use', 'all': 'All tetra2585 apps', 'links': '%s links',
        'crumbLabel': 'Breadcrumb', 'other': '日本語', 'otherLang': 'ja', 'locale': 'en_US', 'store': 'us', 'memo': '英語'},
 'ja': {'crumbApps': 'iPhone アプリ', 'kind': 'iPhone アプリ', 'cta': 'App Store で見る', 'how': '使い方', 'features': '主な機能',
        'privacy': 'プライバシー', 'pricing': '料金', 'faq': 'よくある質問',
        'readPolicy': 'くわしくは<a href="%s" rel="noopener">プライバシーポリシー</a>をご覧ください。', 'seeTerms': '<a href="%s" rel="noopener">利用規約</a>もご覧ください。',
        'support': '%s サポート', 'policy': 'プライバシーポリシー', 'terms': '利用規約', 'all': 'tetra2585 のアプリ一覧', 'links': '%s のリンク',
        'crumbLabel': 'パンくずリスト', 'other': 'English', 'otherLang': 'en', 'locale': 'ja_JP', 'store': 'jp', 'memo': '日本語'},
}

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PAGES = PAGES_ENV or os.path.join(ROOT, 'pages'); OUT = OUT_ENV or ROOT
SITE = 'https://tetra2585.com/apps/'
PROVIDER = json.load(open(os.path.join(ROOT, 'apps.json'), encoding='utf-8'))['provider']
e = lambda s: html.escape(s, quote=True)
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/></svg>'

CSS = r'''
  /* 見た目の約束は一覧ページ (02 の駅) と同じ: 濃い紺の太い線、ずらした影、紙の白。色はアプリごと (pages/*.json の color)。
     動きは付けない (読み込みを軽くし、本文をすぐ読めるようにするため) */
  :root {
    --paper: #FFFDF4; --ink: #1B1840; --ac: %(ac)s; --mist: %(mist)s; --chip: %(chip)s; --red: #FF5A4E;
    --line: 3px solid var(--ink);
    --font: "Zen Maru Gothic", ui-rounded, -apple-system, "Segoe UI", sans-serif;
    --disp: "Dela Gothic One", "Zen Maru Gothic", ui-rounded, sans-serif;
  }
  * { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%%; }
  body { margin: 0; background: var(--paper); color: var(--ink); font-family: var(--font); font-weight: 500; font-size: 17px; line-height: 1.65; }
  img { max-width: 100%%; height: auto; display: block; }
  a { color: inherit; text-underline-offset: 4px; }
  a:focus-visible, summary:focus-visible { outline: 3px solid var(--red); outline-offset: 3px; border-radius: 6px; }
  .wrap { width: min(1040px, 100%% - 40px); margin: 0 auto; }
  h1, h2 { font-family: var(--disp); font-weight: 400; line-height: 1.2; margin: 0; letter-spacing: 0; }
  h1 { font-size: clamp(31px, 5.6vw, 54px); }
  h2 { font-size: clamp(24px, 3.6vw, 34px); }
  h3 { font-size: 19px; font-weight: 900; line-height: 1.35; margin: 0; }
  p { margin: 0; }
  section { padding: clamp(48px, 8vw, 88px) 0; }
  .lead { max-width: 34em; }
  h2 + .lead { margin-top: 14px; }
  .top { padding: 16px 0; }
  .top .wrap { font-size: 14.5px; font-weight: 700; display: flex; justify-content: space-between; align-items: center; gap: 16px; }
  .switch { flex: none; padding: 4px 14px; border: 2px solid var(--ink); border-radius: 999px; text-decoration: none; }
  /* 日本語は、文節の途中で折り返さない */
  html[lang="ja"] :is(h1, h2, h3, .deal) { word-break: auto-phrase; line-break: strict; }
  html[lang="ja"] h1 { font-size: clamp(28px, 5vw, 48px); line-height: 1.3; }
  .crumbs { display: flex; gap: 8px; list-style: none; margin: 0; padding: 0; flex-wrap: wrap; }
  .crumbs li + li::before { content: "/"; margin-right: 8px; opacity: .45; }
  .hero { background: var(--mist); border-top: var(--line); border-bottom: var(--line); padding: clamp(36px, 6vw, 72px) 0 clamp(44px, 7vw, 80px); overflow: hidden; }
  .hero .wrap { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, .85fr); gap: clamp(28px, 5vw, 64px); align-items: center; }
  .name { display: flex; align-items: center; gap: 12px; font-weight: 900; font-size: 19px; margin-bottom: 18px; }
  .name img { width: 52px; height: 52px; border-radius: 13px; border: var(--line); }
  .name small { display: block; font-size: 13.5px; font-weight: 700; opacity: .7; }
  .hero .lead { margin-top: 18px; font-size: clamp(17px, 2vw, 19px); }
  .cta { display: inline-flex; align-items: center; justify-content: center; gap: 10px; min-height: 60px; padding: 0 28px; border-radius: 999px; border: var(--line); background: var(--ink); color: #fff; text-decoration: none; font-weight: 900; font-size: 17.5px; box-shadow: 0 6px 0 var(--red); transition: transform .12s, box-shadow .12s; }
  .cta:hover { transform: translateY(2px); box-shadow: 0 4px 0 var(--red); }
  .cta:active { transform: translateY(6px); box-shadow: 0 0 0 var(--red); }
  .cta svg { width: 20px; height: 20px; flex: none; }
  .hero .cta { margin-top: 28px; }
  .fine { margin-top: 18px; font-size: 14.5px; max-width: 36em; }
  .shot { border: var(--line); border-radius: 30px; box-shadow: 9px 9px 0 var(--ink); background: #fff; overflow: hidden; }
  .hero-art { position: relative; width: min(300px, 78%%); margin: 0 auto; }
  /* このアプリのいちばんの約束を、切符のように出す */
  .deal { position: absolute; left: -22%%; bottom: 9%%; max-width: 110%%; display: flex; align-items: center; gap: 10px; padding: 10px 16px; background: var(--chip); border: var(--line); border-radius: 16px; box-shadow: 5px 5px 0 var(--ink); transform: rotate(-4deg); font-weight: 900; line-height: 1.2; font-size: 13.5px; }
  .deal b { display: block; font-family: var(--disp); font-weight: 400; font-size: 25px; line-height: 1.15; white-space: nowrap; }
  .deal i { font-style: normal; font-size: 22px; }
  .deal.one { font-size: 16.5px; padding: 12px 18px; }
  .mascot { position: absolute; right: -19%%; top: -7%%; width: 40%%; }
  .steps { list-style: none; margin: 36px 0 0; padding: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: clamp(18px, 3vw, 36px); counter-reset: step; }
  .steps li { counter-increment: step; }
  .steps .shot { width: 100%%; max-width: 260px; border-radius: 24px; box-shadow: 6px 6px 0 var(--ink); }
  .steps h3 { margin-top: 22px; display: flex; align-items: center; gap: 10px; }
  .steps h3::before { content: counter(step); flex: none; width: 34px; height: 34px; display: grid; place-items: center; border: var(--line); border-radius: 50%%; background: var(--ac); font-family: var(--disp); font-weight: 400; font-size: 16px; }
  .steps p { margin-top: 8px; font-size: 16px; }
  .tinted { background: var(--mist); border-top: var(--line); border-bottom: var(--line); }
  .feats { list-style: none; margin: 34px 0 0; padding: 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 clamp(28px, 5vw, 64px); }
  .feats li { padding: 18px 0; border-top: 2px solid rgba(27, 24, 64, .22); }
  .feats p { margin-top: 5px; font-size: 16px; }
  /* プライバシー・料金 (読みやすさを優先して、飾らない) */
  .two { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: clamp(36px, 6vw, 80px); }
  .plain { margin: 18px 0 0; padding-left: 1.15em; }
  .plain li { margin-top: 10px; }
  .note { margin-top: 18px; font-size: 15px; }
  .faq { margin-top: 30px; border-top: var(--line); max-width: 780px; }
  .faq details { border-bottom: var(--line); }
  .faq summary { list-style: none; cursor: pointer; padding: 18px 44px 18px 0; position: relative; }
  .faq summary::-webkit-details-marker { display: none; }
  .faq summary::after { content: "+"; position: absolute; right: 6px; top: 50%%; transform: translateY(-50%%); font-family: var(--disp); font-size: 24px; line-height: 1; }
  .faq details[open] summary::after { content: "–"; }
  .faq details p { padding: 0 0 20px; max-width: 40em; }
  .last { text-align: center; }
  .last .lead, .last .fine { margin-left: auto; margin-right: auto; }
  .last .cta { margin-top: 26px; }
  footer { border-top: var(--line); padding: 28px 0 44px; font-size: 14.5px; }
  footer nav { display: flex; flex-wrap: wrap; gap: 8px 22px; font-weight: 700; }
  footer p { margin-top: 16px; max-width: 46em; opacity: .85; }
  @media (max-width: 760px) {
    body { font-size: 16.5px; }
    .hero .wrap { grid-template-columns: 1fr; }
    .hero-art { width: min(250px, 66%%); margin-top: 14px; }
    .deal { left: -26%%; max-width: 135%%; }
    .steps { grid-template-columns: 1fr; gap: 40px; }
    .steps li { display: grid; grid-template-columns: 116px minmax(0, 1fr); column-gap: 18px; align-items: center; }
    .steps .shot { grid-row: span 2; max-width: 100%%; border-radius: 16px; box-shadow: 4px 4px 0 var(--ink); }
    .steps h3 { margin-top: 0; align-self: end; }
    .steps p { align-self: start; }
    .feats, .two { grid-template-columns: 1fr; }
    .cta { width: 100%%; }
  }
  @media (prefers-reduced-motion: reduce) { .cta { transition: none; } }
'''

JS = r'''
(function () {
  'use strict';
  // 集計は一覧ページ (../index.html) と同じ作り。同じ GA4 のプロパティへ送る。手元 (localhost) では送らず、中身はコンソールの __track で見られる
  var ANALYTICS = { ga4: 'G-DWNQFYECS1' }, APP = '%(id)s';
  var SOURCES = ['tiktok', 'instagram', 'youtube', 'x', 'threads', 'share', 'igads', 'fbads', 'tiktokads', 'ytads'];
  var src = (new URLSearchParams(location.search).get('src') || '').toLowerCase();
  var known = SOURCES.indexOf(src) >= 0, campaign = known ? src : 'lp';
  // App Store の印 (ct=)。このページからは %(id)s-lp、SNS の印つきで来たら %(id)s-lp-tiktok のようにして、一覧ページ (lp / tiktok …) と分ける
  var ct = known ? APP + '-lp-' + src : APP + '-lp';
  var LOCAL = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname), trackLog = window.__track = [];
  function track(name, data) {
    data = data || {}; data.src = campaign;
    trackLog.push([name, data]);
    if (!LOCAL && window.gtag) window.gtag('event', name, data);
  }
  if (!LOCAL) {
    window.dataLayer = window.dataLayer || []; window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date()); window.gtag('config', ANALYTICS.ga4);
    var s = document.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ANALYTICS.ga4; document.head.appendChild(s);
  }
  [].forEach.call(document.querySelectorAll('a[data-store]'), function (a) {
    a.href = a.href.replace(/ct=[^&]*/, 'ct=' + ct);
    a.addEventListener('click', function () { track('store', { app: APP, from: APP + '-lp-' + a.getAttribute('data-store') }); });
  });
  // 一覧ページへ戻るリンクには、来た SNS の印を引き継ぐ
  if (known) [].forEach.call(document.querySelectorAll('a[data-keep-src]'), function (a) { a.href += (a.href.indexOf('?') >= 0 ? '&' : '?') + 'src=' + src; });
  track('visit', { lang: '%(lang)s', app: APP, from: APP + '-lp' });
})();
'''

def size(path):
    try:
        from PIL import Image
        return Image.open(os.path.join(ROOT, path)).size
    except Exception:
        return None

def img(path, alt, cls='', lazy=False, up='../'):
    wh = size(path)
    return ('<img%s src="' + up + '%s" alt="%s"%s%s>') % (
        ' class="%s"' % cls if cls else '', e(path), e(alt),
        ' width="%d" height="%d"' % wh if wh else '', ' loading="lazy"' if lazy else '')

def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=1).replace('</', '<\\/') + '\n</script>'

def build(p, lang='en'):
    i = p['id']; t = T[lang]; ja = lang == 'ja'
    if ja: p = dict(p, **p['ja'])
    base = SITE + i + '/'; url = base + ('ja/' if ja else ''); up = '../../' if ja else '../'
    alt_links = ['<link rel="alternate" hreflang="en" href="%s">' % base, '<link rel="alternate" hreflang="ja" href="%sja/">' % base,
                 '<link rel="alternate" hreflang="x-default" href="%s">' % base]
    store = 'https://apps.apple.com/app/apple-store/id%s?pt=%s&amp;ct=%s-lp&amp;mt=8' % (p['storeId'], PROVIDER, i)
    og = 'assets/%s-lp/og%s.jpg' % (i, '-ja' if ja else '')
    L = p['ld']
    app_ld = {
        '@context': 'https://schema.org', '@type': 'MobileApplication', '@id': url + '#app',
        'name': p['name'], 'description': p['ldDescription'], 'url': url,
        'installUrl': 'https://apps.apple.com/app/id' + p['storeId'],
        'sameAs': 'https://apps.apple.com/%s/app/id' % t['store'] + p['storeId'],
        'image': SITE + 'icons/%s.jpg' % i,
        'screenshot': [SITE + s['img'] for s in p['steps']],
        'operatingSystem': L['operatingSystem'], 'availableOnDevice': 'iPhone',
        'applicationCategory': L['category'], 'softwareVersion': L.get('version'), 'contentRating': L['contentRating'],
        'author': {'@type': 'Person', 'name': 'KEISUKE TOMONAGA', 'url': 'https://tetra2585.com/'},
        'featureList': [f[0] + (' — ' if ja else ': ') + f[1] for f in p['features']],
    }
    if L.get('languages'): app_ld['inLanguage'] = L['languages']
    # バージョンは更新のたびに古くなるので、json に "version" を書いたアプリだけ出す
    if not L.get('version'): del app_ld['softwareVersion']
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in p['faq']]}
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'tetra2585', 'item': 'https://tetra2585.com/'},
        {'@type': 'ListItem', 'position': 2, 'name': t['crumbApps'], 'item': SITE},
        {'@type': 'ListItem', 'position': 3, 'name': p['name'], 'item': url}]}
    h = p['hero']
    if h.get('deal'):
        a, b = h['deal']
        deal = '<p class="deal"><span><b>%s</b>%s</span><i aria-hidden="true">→</i><span><b>%s</b>%s</span></p>' % (e(a[0]), e(a[1]), e(b[0]), e(b[1]))
    else:
        deal = '<p class="deal one">%s</p>' % e(h['chip'])
    cta = lambda where: '<a class="cta" data-store="%s" href="%s" rel="noopener">%s%s</a>' % (where, store, ARROW, t['cta'])
    out = ['<!doctype html>', '<html lang="%s">' % lang, '<head>', '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        '<title>%s</title>' % e(p['title']),
        '<meta name="description" content="%s">' % e(p['description']),
        '<meta name="theme-color" content="%s">' % p['color']['mist'],
        '<link rel="canonical" href="%s">' % url] + alt_links + [
        '<meta property="og:type" content="website">', '<meta property="og:site_name" content="tetra2585 Apps">',
        '<meta property="og:title" content="%s">' % e(p['ogTitle']),
        '<meta property="og:description" content="%s">' % e(p['ogDescription']),
        '<meta property="og:url" content="%s">' % url,
        '<meta property="og:image" content="%s">' % (SITE + og),
        '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
        '<meta property="og:locale" content="%s">' % t['locale'], '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="apple-itunes-app" content="app-id=%s">' % p['storeId'],
        '<link rel="icon" href="%sicons/%s.jpg">' % (up, i), '<link rel="apple-touch-icon" href="%sicons/%s.jpg">' % (up, i),
        '<link rel="preconnect" href="https://fonts.googleapis.com">', '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=Zen+Maru+Gothic:wght@500;700;900&display=swap" rel="stylesheet">',
        '<!-- %s の%sの紹介ページ。scripts/build-pages.py が pages/%s.json から作る。このファイルは手で直さない。' % (p['name'], t['memo'], i),
        '     事実は App Store のページを正とする (確認: %s) -->' % p['checked'],
        ld(app_ld), ld(faq_ld), ld(crumbs),
        '<style>' + (V2.CSS if p.get('design') == 2 else CSS) % {'ac': p['color']['accent'], 'mist': p['color']['mist'], 'chip': p['color']['chip']} + '</style>',
        '</head>', '<body>', '',
        '<header class="top"><div class="wrap"><nav aria-label="%s"><ol class="crumbs">' % t['crumbLabel'],
        '  <li><a href="/">tetra2585</a></li>',
        '  <li><a href="/apps/?app=%s&amp;lang=%s" data-keep-src>%s</a></li>' % (i, lang, t['crumbApps']),
        '  <li aria-current="page">%s</li>' % e(p['name']),
        '</ol></nav>', '<a class="switch" href="%s" hreflang="%s" lang="%s" data-keep-src>%s</a>' % ('../' if ja else 'ja/', t['otherLang'], t['otherLang'], t['other']),
        '</div></header>', '', '<main>',
        '  <div class="hero"><div class="wrap">', '    <div>',
        '      <p class="name"><img src="%sicons/%s.jpg" alt="" width="52" height="52"><span>%s<small>%s</small></span></p>' % (up, i, e(p['name']), t['kind']),
        '      <h1>%s</h1>' % e(h['h1']),
        '      <p class="lead">%s</p>' % e(h['lead']),
        '      ' + cta('hero'),
        '      <p class="fine">%s</p>' % e(h['fine']),
        '    </div>', '    <div class="hero-art">',
        '      ' + img(h['shot'], h['shotAlt'], 'shot', up=up),
        '      ' + (img(h['mascot'], h['mascotAlt'], 'mascot', up=up) if h.get('mascot') else ''),
        '      ' + deal,
        '    </div>', '  </div></div>', '',
        '  <section id="how"><div class="wrap">', '    <h2>%s</h2>' % t['how'],
        '    <p class="lead">%s</p>' % e(p['howLead']), '    <ol class="steps">']
    for s in p['steps']:
        out += ['      <li>', '        ' + img(s['img'], s['alt'], 'shot', True, up), '        <h3>%s</h3>' % e(s['title']), '        <p>%s</p>' % e(s['text']), '      </li>']
    out += ['    </ol>', '  </div></section>', '',
        '  <section id="features" class="tinted"><div class="wrap">', '    <h2>%s</h2>' % t['features'], '    <ul class="feats">']
    out += ['      <li><h3>%s</h3><p>%s</p></li>' % (e(a), e(b)) for a, b in p['features']]
    out += ['    </ul>', '  </div></section>', '',
        '  <section><div class="wrap two">', '    <div id="privacy">', '      <h2>%s</h2>' % t['privacy'], '      <ul class="plain">']
    out += ['        <li>%s</li>' % e(x) for x in p['privacy']]
    out += ['      </ul>', '      <p class="note">%s</p>' % (t['readPolicy'] % e(p['links']['privacy'])),
        '    </div>', '    <div id="pricing">', '      <h2>%s</h2>' % t['pricing'], '      <ul class="plain">']
    out += ['        <li>%s</li>' % e(x) for x in p['pricing']]
    out += ['      </ul>', '      <p class="note">%s %s</p>' % (e(p['pricingNote']), t['seeTerms'] % e(p['links']['terms'])),
        '    </div>', '  </div></section>', '',
        '  <section id="faq" class="tinted"><div class="wrap">', '    <h2>%s</h2>' % t['faq'], '    <div class="faq">']
    for n, (q, a) in enumerate(p['faq']):
        out += ['      <details%s><summary><h3>%s</h3></summary><p>%s</p></details>' % (' open' if n == 0 else '', e(q), e(a))]
    out += ['    </div>', '  </div></section>', '',
        '  <section class="last"><div class="wrap">', '    <h2>%s</h2>' % e(p['last']['title']), '    <p class="lead">%s</p>' % e(p['last']['lead']),
        '    ' + cta('footer'), '    <p class="fine">%s</p>' % e(p['last']['fine']), '  </div></section>', '</main>', '',
        '<footer><div class="wrap">', '  <nav aria-label="%s">' % (t['links'] % e(p['name'])),
        '    <a href="%s" rel="noopener">%s</a>' % (e(p['links']['support']), t['support'] % e(p['name'])),
        '    <a href="%s" rel="noopener">%s</a>' % (e(p['links']['privacy']), t['policy']),
        '    <a href="%s" rel="noopener">%s</a>' % (e(p['links']['terms']), t['terms']),
        '    <a href="/apps/?lang=%s" data-keep-src>%s</a>' % (lang, t['all']), '  </nav>',
        '  <p>%s</p>' % e(p['footNote']), '</div></footer>', '',
        '<script>' + JS % {'id': i, 'lang': lang} + '</script>', '</body>', '</html>', '']
    if p.get('design') == 2:
        # 新しいデザイン: <body> から </main> までを入れ替える。head (構造化データなど)・フッター・計測は、上と同じものを使う
        a, b = out.index('<body>') + 1, out.index('</main>') + 1
        out[a:b] = [''] + V2.body(p, t, lang, up, cta, img)
        if p.get('video'): out.insert(len(out) - 4, '<script>' + V2.JS + '</script>')
    d = os.path.join(OUT, i, 'ja') if ja else os.path.join(OUT, i)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write('\n'.join(out))

def og_image(p, lang='en'):
    ja = lang == 'ja'
    if ja: p = dict(p, **p['ja'])
    from PIL import Image, ImageDraw, ImageFont
    INK = (27, 24, 64); W, H = 1200, 630
    font = '/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc' if ja else '/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf'
    f = lambda s: ImageFont.truetype(font, s)
    rgb = lambda c: tuple(int(c[k:k + 2], 16) for k in (1, 3, 5))
    card = Image.new('RGB', (W, H), (255, 253, 244)); d = ImageDraw.Draw(card)
    def rimg(path, w, r, pos, shadow=0, bw=4):
        a = Image.open(os.path.join(ROOT, path)).convert('RGB'); a = a.resize((w, round(a.height * w / a.width)), Image.LANCZOS)
        m = Image.new('L', a.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, a.width - 1, a.height - 1), r, fill=255)
        x, y = pos
        if shadow: d.rounded_rectangle((x + shadow, y + shadow, x + a.width + shadow, y + a.height + shadow), r, fill=INK)
        card.paste(a, pos, m); d.rounded_rectangle((x, y, x + a.width, y + a.height), r, outline=INK, width=bw)
    rimg(p['hero']['shot'], 290, 36, (780, 70), shadow=12, bw=5)
    rimg('icons/%s.jpg' % p['id'], 84, 20, (70, 62))
    d.text((172, 80), p['name'], font=f(40), fill=INK)
    y = 186
    for line in p['og']['lines']:
        s = 72
        while d.textlength(line, font=f(s)) > 660: s -= 2
        d.text((70, y), line, font=f(s), fill=INK); y += 88
    t = p['og']['chip']; ft = f(29); tw = d.textlength(t, font=ft); x0, y0 = 70, 470
    d.rounded_rectangle((x0 + 7, y0 + 7, x0 + tw + 59, y0 + 73), 20, fill=INK)
    d.rounded_rectangle((x0, y0, x0 + tw + 52, y0 + 66), 20, fill=rgb(p['color']['chip']), outline=INK, width=4)
    d.text((x0 + 26, y0 + 16), t, font=ft, fill=INK)
    if p['hero'].get('mascot'):
        g = Image.open(os.path.join(ROOT, p['hero']['mascot'])).convert('RGBA'); g = g.resize((180, round(g.height * 180 / g.width)), Image.LANCZOS)
        card.paste(g, (985, 34), g)
    im = Image.new('RGB', (W, H), rgb(p['color']['mist']))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((18, 18, W - 18, H - 18), 34, fill=255)
    im.paste(card, (0, 0), m); ImageDraw.Draw(im).rounded_rectangle((18, 18, W - 18, H - 18), 34, outline=INK, width=5)
    os.makedirs(os.path.join(ROOT, 'assets', p['id'] + '-lp'), exist_ok=True)
    im.save(os.path.join(ROOT, 'assets', p['id'] + '-lp', 'og-ja.jpg' if ja else 'og.jpg'), quality=86, optimize=True)

for path in sorted(glob.glob(os.path.join(PAGES, '*.json'))):
    p = json.load(open(path, encoding='utf-8'))
    for lang in ('en', 'ja'):
        build(p, lang)
        if '--og' in sys.argv: og_image(p, lang)
    print('作りました:', p['id'] + '/index.html', p['id'] + '/ja/index.html')
