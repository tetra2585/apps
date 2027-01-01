"""紹介ページの新しいデザイン (pages/*.json に "design": 2 と書いたアプリだけ)。build-pages.py から呼ばれる。
最初の画面に録画 (json の video) を大きく置き、段ごとに背景と並べ方を変える。文面は json のものをそのまま使う。
録画を差し替えるとき: assets/ に mp4 (音なし・縦長) と、止まった絵 (poster) を置き、json の video.src / video.poster を書き換える。
video を消すと、hero.shot の画像がそのまま出る。日本語だけ別の録画にするときは、json の ja に video を書く。"""
import html, re
e = lambda s: html.escape(s, quote=True)
CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>'
PLAY = {'en': 'Play the video', 'ja': '動画を再生する'}

CSS = r'''
:root {
  --paper: #FFFDF4; --ink: #1B1840; --ac: %(ac)s; --mist: %(mist)s; --chip: %(chip)s; --red: #FF5A4E; --deep: #2A2468;
  --line: 3px solid var(--ink);
  --font: "Zen Maru Gothic", ui-rounded, -apple-system, "Segoe UI", sans-serif;
  --disp: "Dela Gothic One", "Zen Maru Gothic", ui-rounded, sans-serif;
}
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%%; }
body { margin: 0; background: var(--paper); color: var(--ink); font-family: var(--font); font-weight: 500; font-size: 17px; line-height: 1.7; }
img, video { max-width: 100%%; height: auto; display: block; }
a { color: inherit; text-underline-offset: 4px; }
a:focus-visible, summary:focus-visible, button:focus-visible { outline: 3px solid var(--red); outline-offset: 3px; border-radius: 6px; }
.wrap { width: min(1080px, 100%% - 40px); margin: 0 auto; }
h1, h2 { font-family: var(--disp); font-weight: 400; line-height: 1.2; margin: 0; letter-spacing: 0; }
h1 { font-size: clamp(33px, 5vw, 54px); }
h2 { font-size: clamp(26px, 4vw, 40px); }
h3 { font-size: 19px; font-weight: 900; line-height: 1.4; margin: 0; }
p { margin: 0; }
html[lang="ja"] :is(h1, h2, h3, .deal, .pill) { word-break: auto-phrase; line-break: strict; }
html[lang="ja"] h1 { font-size: clamp(30px, 4.8vw, 50px); line-height: 1.3; }
section { padding: clamp(56px, 8vw, 104px) 0; }
.lead { max-width: 34em; }
h2 + .lead { margin-top: 14px; }

/* 最初の画面: 夜の色の上に、笑顔で解除する録画を大きく置く */
.hero { background: var(--ink); color: var(--paper); padding: 0 0 clamp(48px, 7vw, 88px); overflow: hidden; }
.top { display: flex; justify-content: space-between; align-items: center; gap: 16px; padding: 16px 0; font-size: 14.5px; font-weight: 700; }
.crumbs { display: flex; gap: 8px; list-style: none; margin: 0; padding: 0; flex-wrap: wrap; }
.crumbs li + li::before { content: "/"; margin-right: 8px; opacity: .45; }
.switch { flex: none; padding: 4px 14px; border: 2px solid var(--paper); border-radius: 999px; text-decoration: none; }
.phone.still { background: #fff; }
.hero-grid { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, .9fr); column-gap: clamp(28px, 5vw, 72px); align-items: center; padding-top: clamp(20px, 4vw, 48px);
  grid-template-areas: "name art" "h1 art" "lead art" "cta art" "fine art"; }
.name { grid-area: name; display: flex; align-items: center; gap: 12px; font-weight: 900; font-size: 19px; margin-bottom: 20px; }
.name img { width: 52px; height: 52px; border-radius: 13px; border: 3px solid var(--paper); }
.name small { display: block; font-size: 13.5px; font-weight: 700; opacity: .75; }
.hero h1 { grid-area: h1; }
.hero .lead { grid-area: lead; margin-top: 20px; font-size: clamp(17px, 2vw, 19.5px); }
.cta { display: inline-flex; align-items: center; justify-content: center; gap: 10px; min-height: 62px; padding: 0 30px; border-radius: 999px; border: var(--line); background: var(--ink); color: #fff; text-decoration: none; font-weight: 900; font-size: 18px; box-shadow: 0 6px 0 var(--red); transition: transform .12s, box-shadow .12s; }
.cta:hover { transform: translateY(2px); box-shadow: 0 4px 0 var(--red); }
.cta:active { transform: translateY(6px); box-shadow: 0 0 0 var(--red); }
.cta svg { width: 20px; height: 20px; flex: none; }
.hero .cta, .last .cta { background: var(--chip); color: var(--ink); border-color: var(--paper); }
.hero .cta { grid-area: cta; justify-self: start; margin-top: 30px; }
.fine { font-size: 14.5px; max-width: 36em; }
.hero .fine { grid-area: fine; margin-top: 20px; opacity: .85; }
.art { grid-area: art; position: relative; width: min(300px, 100%%); margin: 0 auto; }
.phone { position: relative; border: 4px solid var(--paper); border-radius: 38px; overflow: hidden; background: #000; box-shadow: 12px 12px 0 var(--ac); aspect-ratio: 480 / 1044; }
.phone video, .phone img { width: 100%%; height: 100%%; object-fit: cover; }
.playbtn { position: absolute; inset: auto 0 18px; margin: 0 auto; width: max-content; padding: 10px 20px; border-radius: 999px; border: var(--line); background: var(--paper); color: var(--ink); font: inherit; font-weight: 900; font-size: 15px; cursor: pointer; }
.playbtn[hidden] { display: none; }
.deal { position: absolute; left: -24%%; bottom: 12%%; display: flex; align-items: center; gap: 10px; padding: 12px 18px; background: var(--chip); color: var(--ink); border: var(--line); border-radius: 16px; box-shadow: 5px 5px 0 var(--red); transform: rotate(-5deg); font-weight: 900; line-height: 1.2; font-size: 14px; }
.deal b { display: block; font-family: var(--disp); font-weight: 400; font-size: 28px; line-height: 1.15; white-space: nowrap; }
.deal i { font-style: normal; font-size: 24px; }
.mascot { position: absolute; right: -20%%; top: -5%%; width: 42%%; }
.vnote { margin-top: 26px; font-size: 13px; text-align: center; opacity: .75; }

/* 使い方: 3 つの画面を、順番に並べる */
.steps { list-style: none; margin: 44px 0 0; padding: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: clamp(20px, 3.4vw, 44px); counter-reset: step; }
.steps li { counter-increment: step; position: relative; padding-top: 30px; }
.steps li::before { content: counter(step); position: absolute; left: -6px; top: 0; z-index: 1; width: 58px; height: 58px; display: grid; place-items: center; border: var(--line); border-radius: 50%%; background: var(--chip); font-family: var(--disp); font-size: 26px; box-shadow: 3px 3px 0 var(--ink); }
.shot { border: var(--line); border-radius: 26px; box-shadow: 7px 7px 0 var(--ink); background: #fff; overflow: hidden; }
.steps .shot { width: 100%%; max-width: 270px; }
.steps h3 { margin-top: 24px; font-size: 21px; }
.steps p { margin-top: 8px; font-size: 16px; }

/* 合う人: 黄色い帯に、札を並べる */
.fit { background: var(--chip); border-top: var(--line); border-bottom: var(--line); }
.pills { list-style: none; margin: 30px 0 0; padding: 0; display: flex; flex-wrap: wrap; gap: 14px; }
.pill { display: flex; align-items: center; gap: 12px; padding: 14px 20px 14px 14px; background: var(--paper); border: var(--line); border-radius: 18px; box-shadow: 4px 4px 0 var(--ink); font-weight: 700; line-height: 1.45; }
.pill svg { flex: none; width: 30px; height: 30px; padding: 5px; border-radius: 50%%; background: var(--ink); color: var(--chip); }
.notfit { margin-top: 30px; max-width: 40em; padding: 16px 20px; border: 2.5px dashed var(--ink); border-radius: 16px; font-size: 16px; }

/* ほかのアプリ制限との違い: 左にそのタイプ、右に Miveliq */
.cmp-grid { display: grid; grid-template-columns: minmax(0, 1fr) 230px; gap: clamp(28px, 5vw, 64px); align-items: start; margin-top: 36px; }
.cmp { list-style: none; margin: 0; padding: 0; display: grid; gap: 18px; }
.cmp li { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); border: var(--line); border-radius: 20px; overflow: hidden; background: #fff; }
.cmp li > div { padding: 18px 20px; display: flex; flex-direction: column; justify-content: center; }
.cmp .us { background: var(--mist); border-left: var(--line); }
.cmp small { display: block; margin-bottom: 4px; font-size: 12.5px; font-weight: 900; opacity: .7; }
.cmp p { margin-top: 6px; font-size: 16px; }
.cmp .us p { margin-top: 0; font-weight: 700; }
.cmp-shot figcaption { margin-top: 16px; font-size: 13.5px; line-height: 1.55; }
.after { margin-top: 26px; font-weight: 700; }
.cmp-shot { margin: 0; }
.feat-grid.noshots { grid-template-columns: 1fr; }

/* 主な機能: うすい紫の帯。左に画面、右に一覧 */
.tinted { background: var(--mist); border-top: var(--line); border-bottom: var(--line); }
.feat-grid { display: grid; grid-template-columns: 300px minmax(0, 1fr); gap: clamp(32px, 6vw, 80px); align-items: start; margin-top: 40px; }
.pair { position: relative; height: 560px; }
.pair .shot { position: absolute; width: 215px; }
.pair .shot:first-child { left: 0; top: 0; transform: rotate(-4deg); }
.pair .shot:last-child { right: 0; top: 92px; transform: rotate(3deg); }
.feats { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
.feats li { padding: 18px 20px; background: var(--paper); border: var(--line); border-radius: 18px; }
.feats p { margin-top: 5px; font-size: 15.5px; line-height: 1.6; }

/* プライバシーと料金: 2 枚の紙 */
.two { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: clamp(24px, 4vw, 44px); align-items: start; }
.sheet { padding: clamp(24px, 3.4vw, 38px); background: #fff; border: var(--line); border-radius: 24px; box-shadow: 7px 7px 0 var(--ac); }
.sheet h2 { font-size: clamp(23px, 3vw, 30px); }
.plain { margin: 18px 0 0; padding-left: 1.15em; }
.plain li { margin-top: 10px; }
.note { margin-top: 18px; font-size: 15px; }

.faqsec { padding-top: 0; }
.faq { margin-top: 30px; border-top: var(--line); max-width: 800px; }
.faq details { border-bottom: var(--line); }
.faq summary { list-style: none; cursor: pointer; padding: 20px 48px 20px 0; position: relative; }
.faq summary::-webkit-details-marker { display: none; }
.faq summary::after { content: "+"; position: absolute; right: 4px; top: 50%%; transform: translateY(-50%%); width: 34px; height: 34px; display: grid; place-items: center; border: var(--line); border-radius: 50%%; background: var(--chip); font-family: var(--disp); font-size: 20px; line-height: 1; }
.faq details[open] summary::after { content: "–"; background: var(--ac); }
.faq details p { padding: 0 0 22px; max-width: 40em; }

.last { background: var(--ink); color: var(--paper); text-align: center; }
.last img { width: 130px; margin: 0 auto 18px; }
.last .lead, .last .fine { margin-left: auto; margin-right: auto; }
.last .cta { margin-top: 28px; }
.last .fine { margin-top: 20px; opacity: .85; }
footer { padding: 28px 0 44px; font-size: 14.5px; }
footer nav { display: flex; flex-wrap: wrap; gap: 8px 22px; font-weight: 700; }
footer p { margin-top: 16px; max-width: 46em; opacity: .85; }

@media (max-width: 860px) {
  .cmp-grid { grid-template-columns: 1fr; }
  .cmp-shot { display: grid; grid-template-columns: 130px minmax(0, 1fr); gap: 18px; align-items: center; }
  .cmp-shot figcaption { margin-top: 0; }
  .feat-grid { grid-template-columns: 1fr; }
  .pair { height: 430px; width: min(330px, 100%%); margin: 0 auto; }
  .pair .shot { width: 52%%; }
  .pair .shot:last-child { top: 70px; }
}
@media (max-width: 760px) {
  body { font-size: 16.5px; }
  .hero-grid { grid-template-columns: 1fr; grid-template-areas: "name" "h1" "lead" "art" "cta" "fine"; }
  .art { width: min(270px, 70%%); margin-top: 40px; }
  .deal { left: -24%%; }
  .deal b { font-size: 23px; }
  .hero .cta { justify-self: stretch; margin-top: 18px; }
  .cta { width: 100%%; }
  .steps { grid-template-columns: 1fr; gap: 34px; }
  .steps li { display: grid; grid-template-columns: 124px minmax(0, 1fr); column-gap: 18px; align-items: center; padding-top: 14px; }
  .steps li::before { width: 44px; height: 44px; font-size: 20px; left: -8px; }
  .steps .shot { grid-row: span 2; border-radius: 16px; box-shadow: 4px 4px 0 var(--ink); }
  .steps h3 { margin-top: 0; align-self: end; }
  .steps p { align-self: start; }
  .pill { width: 100%%; }
  .cmp li { grid-template-columns: 1fr; }
  .cmp .us { border-left: 0; border-top: var(--line); }
  .feats, .two { grid-template-columns: 1fr; }
}
@media (prefers-reduced-motion: reduce) { .cta { transition: none; } }
'''

# 動きを減らす設定の人には、録画を自動で流さない (止まった絵と、再生のボタンを出す)。JavaScript がなければ、絵だけが出る
JS = r'''
(function () {
  var v = document.getElementById('demo'), b = document.getElementById('play');
  if (!v) return;
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function go() { var p = v.play(); if (p && p.catch) p.catch(function () { b.hidden = false; }); }
  if (calm) b.hidden = false; else go();
  b.addEventListener('click', function () { b.hidden = true; go(); });
})();
'''


def split(text, name):
    """「そのタイプの説明」と「このアプリの説明」に分ける (文は変えない)。分けられなければ、右の列は空になる"""
    m = re.search('(With %s|%s)' % (re.escape(name), re.escape(name)), text)
    return (text[:m.start()].strip(), text[m.start():].strip()) if m and m.start() else (text, '')


def body(p, t, lang, up, cta, img):
    """<main> の中身 (最初の画面 〜 最後の段)。p は言語を重ねた json、t は build-pages.py の決まった言葉"""
    i = p['id']; ja = lang == 'ja'; h = p['hero']; v = p.get('video')
    if h.get('deal'):
        a, b = h['deal']
        deal = '<p class="deal"><span><b>%s</b>%s</span><i aria-hidden="true">→</i><span><b>%s</b>%s</span></p>' % (e(a[0]), e(a[1]), e(b[0]), e(b[1]))
    else:
        deal = '<p class="deal">%s</p>' % e(h['chip'])
    if v:
        phone = ('<div class="phone"><video id="demo" muted loop playsinline preload="metadata" poster="%s%s" aria-label="%s"><source src="%s%s" type="video/mp4"></video>'
                 '<button class="playbtn" id="play" type="button" hidden>%s</button></div>') % (up, e(v['poster']), e(v['label']), up, e(v['src']), PLAY[lang])
    else:
        phone = '<div class="phone still">%s</div>' % img(h['shot'], h['shotAlt'], up=up)
    o = ['<main>', '  <div class="hero"><div class="wrap">',
         '    <header class="top"><nav aria-label="%s"><ol class="crumbs">' % t['crumbLabel'],
         '      <li><a href="/">tetra2585</a></li>',
         '      <li><a href="/apps/?app=%s&amp;lang=%s" data-keep-src>%s</a></li>' % (i, lang, t['crumbApps']),
         '      <li aria-current="page">%s</li>' % e(p['name']),
         '    </ol></nav><a class="switch" href="%s" hreflang="%s" lang="%s" data-keep-src>%s</a></header>' % ('../' if ja else 'ja/', t['otherLang'], t['otherLang'], t['other']),
         '    <div class="hero-grid">',
         '      <p class="name"><img src="%sicons/%s.jpg" alt="" width="52" height="52"><span>%s<small>%s</small></span></p>' % (up, i, e(p['name']), t['kind']),
         '      <h1>%s</h1>' % e(h['h1']), '      <p class="lead">%s</p>' % e(h['lead']),
         '      ' + cta('hero'), '      <p class="fine">%s</p>' % e(h['fine']),
         '      <div class="art">', '        ' + phone,
         '        ' + (img(h['mascot'], h['mascotAlt'], 'mascot', up=up) if h.get('mascot') else ''),
         '        ' + deal,
         ('        <p class="vnote">%s</p>' % e(v['note'])) if v and v.get('note') else '',
         '      </div>', '    </div>', '  </div></div>', '',
         '  <section id="how"><div class="wrap">', '    <h2>%s</h2>' % t['how'], '    <p class="lead">%s</p>' % e(p['howLead']), '    <ol class="steps">']
    for s in p['steps']:
        o += ['      <li>' + img(s['img'], s['alt'], 'shot', True, up) + '<h3>%s</h3><p>%s</p></li>' % (e(s['title']), e(s['text']))]
    o += ['    </ol>', '  </div></section>', '']
    if p.get('fit'):
        f = p['fit']
        o += ['  <section id="fit" class="fit"><div class="wrap">', '    <h2>%s</h2>' % e(f['title']), '    <ul class="pills">']
        o += ['      <li class="pill">%s<span>%s</span></li>' % (CHECK, e(x)) for x in f['items']]
        o += ['    </ul>', '    <p class="notfit">%s</p>' % e(f['note']), '  </div></section>', '']
    if p.get('compare'):
        c = p['compare']; s0 = p['steps'][c.get('shotStep', 0)]   # 横に置く画面写真 (何番目のステップの絵か)
        o += ['  <section id="compare"><div class="wrap">', '    <h2>%s</h2>' % e(c['title']), '    <p class="lead">%s</p>' % e(c['lead']),
              '    <div class="cmp-grid">', '      <div>', '        <ul class="cmp">']
        for name, text in c['items']:
            x, y = split(text, p['name'])
            o += ['          <li><div><h3>%s</h3><p>%s</p></div>%s</li>' % (e(name), e(x), ('<div class="us"><p>%s</p></div>' % e(y)) if y else '')]
        o += ['        </ul>', '        <p class="after">%s</p>' % e(c['note']), '      </div>',
              '      <figure class="cmp-shot">%s<figcaption>%s</figcaption></figure>' % (img(s0['img'], s0['alt'], 'shot', True, up), e(s0['alt'])),
              '    </div>', '  </div></section>', '']
    o += ['  <section id="features" class="tinted"><div class="wrap">', '    <h2>%s</h2>' % t['features'], '    <div class="feat-grid%s">' % ('' if p.get('shots') else ' noshots')]
    if p.get('shots'):
        o += ['      <div class="pair">%s</div>' % ''.join(img(a, b, 'shot', True, up) for a, b in p['shots'][:2])]
    o += ['      <ul class="feats">'] + ['        <li><h3>%s</h3><p>%s</p></li>' % (e(a), e(b)) for a, b in p['features']]
    o += ['      </ul>', '    </div>', '  </div></section>', '',
          '  <section><div class="wrap two">', '    <div class="sheet" id="privacy">', '      <h2>%s</h2>' % t['privacy'], '      <ul class="plain">']
    o += ['        <li>%s</li>' % e(x) for x in p['privacy']]
    o += ['      </ul>', '      <p class="note">%s</p>' % (t['readPolicy'] % e(p['links']['privacy'])), '    </div>',
          '    <div class="sheet" id="pricing">', '      <h2>%s</h2>' % t['pricing'], '      <ul class="plain">']
    o += ['        <li>%s</li>' % e(x) for x in p['pricing']]
    o += ['      </ul>', '      <p class="note">%s %s</p>' % (e(p['pricingNote']), t['seeTerms'] % e(p['links']['terms'])), '    </div>', '  </div></section>', '',
          '  <section id="faq" class="faqsec"><div class="wrap">', '    <h2>%s</h2>' % t['faq'], '    <div class="faq">']
    for n, (q, a) in enumerate(p['faq']):
        o += ['      <details%s><summary><h3>%s</h3></summary><p>%s</p></details>' % (' open' if n == 0 else '', e(q), e(a))]
    L = p['last']
    o += ['    </div>', '  </div></section>', '',
          '  <section class="last"><div class="wrap">', ('    ' + img(h['mascot'], '', '', True, up)) if h.get('mascot') else '', '    <h2>%s</h2>' % e(L['title']),
          '    <p class="lead">%s</p>' % e(L['lead']), '    ' + cta('footer'), '    <p class="fine">%s</p>' % e(L['fine']), '  </div></section>', '</main>', '']
    return [x for x in o if x != '']
