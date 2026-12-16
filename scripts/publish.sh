#!/bin/sh
# 変更を公開する。公開先は https://tetra2585.com/apps/ (リポジトリ tetra2585/tetra2585.com の apps/)。
# テトラニコの画面 niko.html は https://tetra2585.com/niko/ に出す (画像とデータは apps/ のものを使う)。
#   sh scripts/publish.sh "Add TOVIQU"
# 1. このリポジトリ (元のファイル) をコミットして送る
# 2. 公開用のファイルを handoff/site/apps/ へ写し、tetra2585.com のリポジトリをコミットして送る
# 古い URL https://tetra2585.github.io/apps/ は docs/ の転送ページが新しい URL へ移動させる
set -eu
cd "$(dirname "$0")/.."
msg="${1:-Update the app list}"
site="handoff/site"
# apps.json が壊れていると、ページにアプリが何も出なくなるので先に確かめる
python3 -c "import json; d=json.load(open('apps.json')); assert d['apps'], 'apps.json にアプリがありません'"
if grep -q '"TODO"' apps.json; then
  echo "apps.json に TODO が残っています。文章を書いてから公開してください" >&2
  exit 1
fi
if [ ! -d "$site/.git" ]; then
  echo "$site がありません。git clone https://github.com/tetra2585/tetra2585.com.git $site を先に行ってください" >&2
  exit 1
fi
# 一覧ページの構造化データ (検索向け) と、アプリごとの紹介ページを作り直す
python3 scripts/build-ld.py
python3 scripts/build-pages.py
git add -A
if git diff --cached --quiet; then
  echo "元のファイルに変更はありません"
else
  git commit -q -m "$msg"
  git push -q origin main
fi
# 公開先を最新にしてから写す (GitHub 側でドメインの指定ファイルが書き換わることがある)
git -C "$site" pull -q --rebase origin main
mkdir -p "$site/apps"
rsync -a --delete --exclude .DS_Store index.html apps.json "$site/apps/"
rsync -a --delete --exclude .DS_Store assets icons "$site/apps/"
# アプリごとの紹介ページ (英語は https://tetra2585.com/apps/miveliq/、日本語はその下の ja/。pages/*.json の数だけある)。増やしたら handoff/site/sitemap.xml にも足す
for f in pages/*.json; do
  id="$(basename "$f" .json)"
  rsync -a --delete --exclude .DS_Store "$id" "$site/apps/"
done
mkdir -p "$site/niko"
cp niko.html "$site/niko/index.html"
git -C "$site" add -A apps niko
if git -C "$site" diff --cached --quiet; then
  echo "公開先に変更はありません"
  exit 0
fi
git -C "$site" commit -q -m "$msg"
git -C "$site" push -q origin main
echo "公開しました: https://tetra2585.com/apps/ と https://tetra2585.com/niko/ (反映まで数分かかることがあります)"
