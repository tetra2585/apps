# tetra2585 Apps

個人開発の iPhone アプリの一覧ページ。各 SNS のプロフィールのリンクに使う（LOVOW・Miveliq で共通）。
公開先は https://tetra2585.com/apps/ 。このフォルダ（リポジトリ `tetra2585/apps`）が元のファイルで、`sh scripts/publish.sh` が公開用のファイルを `handoff/site/apps/`（リポジトリ `tetra2585/tetra2585.com` の手元の写し）へ写して送る。
ページは 2 つに分かれている（2026-12 から）。

- `index.html` → https://tetra2585.com/apps/ （路線の 02 の駅）: アプリの一覧。法人向けページ（01 の駅）と同じ、落ち着いた作り。文章は `apps.json` のものだけを出す。
- `niko.html` → https://tetra2585.com/niko/ （03 の駅）: テトラニコの画面。下の「ページ本体」「テトラニコ」の説明（夜空、触れる iPhone、診断、ダンス、AR、写真、集計の `demo` 以降の項目）は、こちらのもの。画像とデータは `/apps/` のものを使う（`<base href="/apps/">`）。

古い URL https://tetra2585.github.io/apps/ は、`docs/` の転送ページ（`tetra2585/apps` の GitHub Pages、`main` の `/docs`）が新しい URL へ移動させる。`?src=` などの印は引き継がれる。

## SNS のプロフィールに置くリンク

`?src=` が App Store のキャンペーンの印（`ct=`）になり、App Store Connect → アナリティクス → キャンペーンで SNS ごとのダウンロード数がわかる（`?src=` なしは `ct=lp`）。

| SNS | リンク |
|---|---|
| TikTok | https://tetra2585.com/apps/?src=tiktok |
| Instagram | https://tetra2585.com/apps/?src=instagram |
| YouTube（チャンネルのリンク） | https://tetra2585.com/apps/?src=youtube |
| X | https://tetra2585.com/apps/?src=x |

広告の誘導先には広告用の印を付ける（普段の投稿と分けて測るため）: `?src=igads`（Instagram 広告）、`fbads`（Facebook 広告）、`tiktokads`、`ytads`。Meta の広告は App Store のリンクを直接使えない（「アプリのインストール」が目的の広告だけ）ので、このページを誘導先にする。例: `https://tetra2585.com/apps/?src=igads&app=miveliq&lang=en`

ほかのパラメータ: `?app=miveliq` でそのアプリを先頭に出し「動画で見たのは…」を表示、`?lang=ja|en` で言語を固定（なければ端末の言語。画面右上で切り替えも可）。

## 集計

数える場所は 2 つある。

- **App Store Connect**（ダウンロード）: 上の `?src=` の印で、SNS ごとのダウンロード数がわかる。
- **サイトの集計**（訪問と、ページの中で何をしたか）: `index.html` の `ANALYTICS` に ID を入れると送り始める。空のあいだは何も送らない。`umami` は Umami Cloud の Website ID、`ga4` は Google アナリティクスの測定 ID（`G-…`）。どちらか片方でよい。手元（localhost）では送らない。送るはずの中身は、ブラウザのコンソールで `__track` を見るとわかる。

今は Google アナリティクスのプロパティ「tetra2585 Apps」（測定 ID `G-DWNQFYECS1`）に送っている。Infipix 用のプロパティとは別。下の表の値のうち `src` `app` `from` `section` `kind` `sns` `key` は、レポートで使えるようにカスタム ディメンションとして登録済み（値を増やしたら、管理 → カスタム定義 で足す）。

送る内容。どれにも `src`（どの SNS から来たか）が付く。

| 名前 | いつ | 付く値 |
|---|---|---|
| `visit` | ページを開いた | `lang`, `app`（`?app=` の指定） |
| `reach` | 章が画面に入った（章ごとに 1 回） | `section` = about / apps / stage / finale |
| `demo` | アプリの体験をやり終えた（アプリごとに 1 回） | `app` |
| `store` | App Store へのボタンを押した | `app`, `from` = theater / dock / quiz / list |
| `quiz_open` / `quiz_result` | 診断を開いた / 結果が出た | `app`（結果のみ） |
| `camera` | 最後の章で撮り方を選んだ | `kind` = live（カメラ）/ file（端末のカメラ・写真）/ none（カメラなし）/ denied（カメラを使えなかった） |
| `photo` | 写真を開いた | `from` = pashlo / finale, `cast`（写ったキャラの数）, `rare`（レアなら 1） |
| `share` | シェアのボタンを押した | `kind` = quiz / photo / score / video |
| `toss` | 回っているアイコンをはじいた | `app` |
| `score` | ダンスのスコアをカードにした | `n`（ステップ数）, `rank`（0〜3） |
| `ar` | AR を開いた | `kind` = stand（立つ）/ dance（踊る） |
| `video` | ニコと踊る動画を録り終えた | `kind` = live（カメラあり）/ none（カメラなし） |
| `voice` | ニコの声を再生した | |
| `secret` | ひみつを見つけた | `key`, `n`（見つけた数） |
| `follow` | SNS へのボタンを押した | `sns` |

## ファイル

- `index.html` — ページ本体（夜空・オーロラ、アプリごとの紹介、立体的に傾く iPhone）。外部のライブラリは使わない（フォントだけ Google Fonts）
- `apps.json` — アプリの一覧。文章（ja / en）、App Store の ID、画面、キャラクター、色（`theme`）
- `icons/` `assets/` — アイコン、画面（540px 幅の JPEG）、キャラクター（透過 PNG）
- `assets/niko/` — テトラニコの画像と声（顔、開幕・手を振る・話す・ダンスの連番、シェアカード用、自己紹介の声 `voice.m4a`、SNS のリンク画像 `og.jpg`）
- `scripts/add-app.py` — アプリを足す・画像を入れ直す
- `scripts/build-niko.py` — テトラニコの画像を作り直す
- `scripts/publish.sh` — コミットして公開

## テトラニコ（案内役）

ページの案内役は V モデルのテトラニコ。モデルをブラウザで動かすのではなく、レンダー済みの透過 PNG から切り出した画像（`assets/niko/`）を使う。

- **開幕**: 初めて来た人にだけ、地味なページの下からニコが出てきて、画面を割る演出を見せる（`?intro=1` で必ず見せる、`?intro=0` で見せない。「動きを減らす」設定の端末では出ない）
- **会話の窓**: 画面下でニコが喋る。`?src=` の SNS 名、時間帯、見ている章に合わせてセリフが変わる。アプリごとのセリフは `apps.json` の `ja.niko` / `en.niko`（無ければキャッチコピーを読む）
- **触れる iPhone**: アプリ一覧は、画面に固定した 1 台の iPhone の中身がスクロールで入れ替わる形。アプリごとに、画面の上で動作を 1 つやらせる（Miveliq: 笑顔のつまみでロック解除／TOVIQU: 勤務開始で封印／LOVOW: 約束を宣言して「できた」／PASHLO: 何もしなくても勝手に撮る）。動作は `index.html` の `DEMOS[アプリの id]`、文言は `TEXT` の `demo`。`DEMOS` に無いアプリは、画面が切り替わるだけで並ぶ。動作を終えると、画面は指で左右にめくれる（左右の端のタップでも送れる）。「↻」で動作をやり直せる。「動きを減らす」設定の端末では、固定しない従来の並び（説明文と特徴つき）で出す
- **診断**: 3 問でアプリを 1 つ選び、シェア用の縦長カード（1080x1920）を作る。入口はヒーローのボタン。カードは PASHLO で撮れる写真と同じ形（白いふちの写真に、ニコと、触ったアプリのキャラが写る）。シェアされたリンクは `?src=share` になり、App Store のキャンペーンで数えられる。質問と配点は `index.html` の `TEXT.*.quiz`（アプリを足したら配点にも足す）
- **自己紹介**: ヒーローのすぐ下、アプリ一覧の前に「ニコって、誰？」の章。「声で聞く」を押すと、自己紹介動画の声（英語）に合わせてニコが話し、字幕が出る。文面は `index.html` の `aboutSay` / `aboutFacts` / `aboutSubs`
- **隠しステージ**: タップするほどニコが踊る。ひみつは 4 つ（ニコを何度もタップ／ページを離れて戻る／踊らせる／4 つのアプリを全部触る）
- **最後の章**: 「ニコと撮る」で、その時点で触ったアプリのキャラと写真を撮れる。カメラを起動すると、自分の隣にニコが写る（`camOpen`）。カメラを使えない端末では、端末のカメラか写真の選択に切り替わる。カメラなしでも撮れる。写真は端末の中で作り、どこにも送らない。その下に TikTok・YouTube・Instagram へのリンク（`index.html` の `#finale`）
- **ステージのおまけ**: 10 回叩くと「スコアをカードにする」が出る（ステップ数、1 秒あたりの最高タップ数、称号。`drawScore`）。「ニコと踊る動画を撮る」は、踊るニコを 5 秒の縦動画（720x1280・音なし）にする。カメラを入れると自分の隣で踊る（`recOpen`。画面の canvas を MediaRecorder で録る。録画できないブラウザでは、その旨を出す）
- **AR**: 「ニコを、部屋に立たせる。」の章（`#ar`）。iPhone / iPad の Safari でタップすると AR Quick Look が開き、実物大（160cm）のニコが床に立つ。立つ・踊るの 2 つ（`assets/niko/niko-ar.usdz` 33MB / `niko-ar-dance.usdz` 37MB。見た目を優先した v2）。USDZ はモデル側で作り（`~/project/Vmodel/tetra_teto/CLAUDE.md` の「AR 用 USDZ v2」）、`python3 scripts/build-niko.py --ar-only` で写してボタンの絵を作る。ほかの端末では押せなくして案内を出す
- **写真のふち**: 曜日で紙の色とスタンプが変わる（`DAYS`）。20 回に 1 回、虹色に光るレアが出る（`?rare=1` で必ず出る）
- **小さなしかけ**: どこをタップしても三角がはじける／回っているアイコンは指で横にはじける（壁で跳ねて軌道に戻る）／マウスやスマホの傾きで、星・輪・アイコン・ニコが違う速さでずれる（iPhone はフッターの「スマホを傾けて動かす」で許可してから）／時間で空の色が変わる（朝・昼・夕方・夜。`?sky=morning` などで試せる）
- **見た目**: 色はニコに合わせて紺・水色・白（`:root` の変数）。アプリごとの色は、触れる iPhone の中だけで使う
- 画像の作り直し: `python3 scripts/build-niko.py`（元の連番は `~/project/Vmodel/tetra_teto/renders` の `tetraniko_intro_v037`、声は `audio/tetraniko_intro.wav`。声の変換は macOS の `afconvert`。コマ番号や大きさを変えたら `index.html` の `NIKO` も合わせる）

## 手元で見る

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

http://localhost:8765/?src=tiktok&app=miveliq を開く（`file://` で開くと apps.json が読めない）。Claude Code では `.claude/launch.json` の `tetra2585-apps` で起動できる。

## アプリを足す

```bash
python3 scripts/add-app.py --id toviqu --store-id <App Store の ID> --name TOVIQU \
  --screens-ja <日本語のスクリーンショットのフォルダ> --screens-en <英語のフォルダ> \
  --shots 01_home:home,02_x:x,03_y:y --mascot <キャラの透過 PNG>
```

`apps.json` に入った `TODO` の文章と `theme` の色を書き換え、手元で見てから公開する。並び順は `apps.json` の順（`?app=` で来た人にはそのアプリが先頭）。

## 公開

```bash
sh scripts/publish.sh "Add TOVIQU"
```

`apps.json` に `TODO` が残っていると止まる。

## 法人向けサービス

「TETRA 採用コンテンツ制作」の紹介枠（`#biz`）。サービス名と紹介文だけを載せる。販売条件の全文はここには置かない。

- 正式ページは tetra2585.com 側（Squarespace）に一本化する。候補は https://tetra2585.com/recruitment
- 正式ページの公開と表示を確かめたら、`index.html` の `BIZ_URL` に URL を入れる。枠のリンク「サービス内容・料金のご案内」とフッターのリンクが有効になる。空のあいだは「準備中」と出て、リンクにならない
- リンクのタップは `biz`（`from` = list・footer）で数える
- アプリのサポート窓口・規約・月額料金は、このサービスに使わない
- Squarespace に貼る原稿は `handoff/`（公開しないフォルダ。`.gitignore` に入れてある）
