# Yohako News｜GitHub Pages 公開用スターター

想定: 新規リポジトリ yohako-news と news.yohakostudio.com。既存の教材サイトは変更しない。

## 公開前に毎号行うこと（公開リポジトリへのコミットも公開に含む）

1. **非公開の作業領域**で、公開一次ソースだけからHTMLを書く。個人名・勤務先等は、ニュースの公的な登場人物や公表企業と、購読者本人・関係者を明確に区別する。後者の属性・個人情報・個別事情・非公開の勤務情報や社内資料は一切入れない。元プロンプトやチャットはコピーしない。公開する前に本文、リンク先、隠し要素、属性を別パスで見直す。画像はこのスターターでは公開対象外。
2. 公開可能と内容確認できたHTMLだけを `site/YYYY/MM/DD/index.html` に入れる。既存のアーカイブは残し、`site/index.html` と `site/archive/index.html` を更新する。
3. 確認した公開版とレビュー記録のハッシュが一致する状態で `python3 scripts/privacy_gate.py site --reviews reviews.json` を実行。失敗、判断不能、内容編集後の未レビューがあれば**コミット・公開・リンク送信を止める**。機械検査は一般的な個人情報や隠し情報の補助であり、文脈の確認を置き換えない。
4. チェック済みの公開用ファイルだけを新規リポジトリに反映する。GitHub Actionsでも検査が通らなければPagesへのデプロイは実行されない。Actionsのガードは補助で、いったんpublicに置いたデータは検査失敗でも見えるので、手順1〜3を省略しない。
5. HTTPSの当日号が匿名で閲覧でき、内容も意図した版と一致することを確認してから、その日付の固定リンクを本人へ送る。失敗時に未公開のリンクを送らない。

## 初回の設定

GitHub PagesのBuild and deploymentはGitHub Actionsを選ぶ。GitHub側で Custom domain に `news.yohakostudio.com` を登録し、Cloudflare DNSにサブドメイン `news` のCNAMEをGitHubアカウントの `takahito-0398.github.io` に向けて追加（DNS only）。既存レコードを変更しない。HTTPSが使えることを確認した後に切り替える。

トークンや元のチャット、非公開の分類表は、決してこのリポジトリへ置かない。
