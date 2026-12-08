---
name: kyouzai
description: 学びたい分野を、研究に基づく学習法で体系的に深く身につけるための講座を作り、続ける。知識地図・図解入りの授業・事前テスト・自己説明・確認テスト・概念地図づくり・間隔反復（FSRS）の復習を1つの対話型学習ページにまとめ、同じデータから教科書も作る。「〜を体系的に学びたい」「〜の講座／教材／教科書を作って」「次を学ぶ」「学習の続き」「progress.json を渡すので次を」などで使う。
metadata:
  version: "1.0.0"
  language: ja
---

# KYOUZAI：研究に基づく体系学習の講座づくり

講座の本体は1つの `course.json`。そこから2つを作る。
- **学習ページ**（`index.html`）：知識地図、授業、復習、進み具合。学習者はここで学ぶ。記録はブラウザに残り、`progress.json` として書き出せる。
- **教科書**（`book.md` → 必要なら文書にする）：通読用。

授業の順番、復習の仕方、図の置き方は、学習科学の研究で効果が確かめられたやり方に合わせてある（根拠と文献は [learning-science.md](references/learning-science.md)）。勝手に順番や仕組みを省かない。

## 最初に決めること
会話から次を読み取る。足りなければ、最初の返答で1〜2問だけ聞き、残りは妥当な既定値で進めて仮定を書く。
- 分野と、学ぶ目的（何ができるようになりたいか）
- 今の知識（初学者／学部程度／専門）
- 深さと広さ（入門の全体像／学部の標準／専門的な論点まで）
- 最初の講座の大きさ（既定：3〜5章、20〜40項目。大きい分野は講座を分ける）

## 手順
### 1. 調べる（[authoring.md](references/authoring.md) の1）
- 標準的な範囲を、異なる著者の教科書2冊以上・大学のシラバス2件以上で確かめる。専門の深さが要るなら総説と原典も。
- 読んだ範囲を `sources[].access` に正直に書く。要旨だけの文献の細部を、読んだように書かない。
- 調べた範囲と、扱わないことを `scope.md` に書く。

### 2. 知識の地図を作る（authoring.md の2）
- 項目＝1授業で身につく1つの到達目標（能力で書く）。前提（`requires`）は「無いと次が分からない」ものだけ。意味のつながりは `relations` に、ラベル付きで。
- 深さは、同じ概念について 理解 → 応用 → 分析・評価 の項目を重ねて作る。専門性は論争・原典の論証・事例の項目で作る。
- 先に全体の地図（章・項目・前提・関係）だけを作り、学習者に見せてから授業を書いてよい。

### 3. 授業とカードを書く（authoring.md の3〜4、[visual-design.md](references/visual-design.md)）
各項目に、この順で書く：予想問題 → なぜ学ぶか → 本文（結論→理由→例と反例、構造のある所は直後に図解、手順は手本、よくある誤解、似た概念の比較、出典と確かさ）→ 自己説明の問い → まとめ → 地図づくりの線 → 復習カード2〜6枚。
- 図解は `diagram` ブロック（flow, tree, cycle, steps, table, matrix, venn, timeline, bars）。構造のある内容には必ず図を置く。
- カードは1枚で1つのことだけを問う。似た項目どうしを見分ける `discriminate` カードを入れる。
- 主張の確かさ（実証・理論・哲学・仮説）を `evidence` と `source` ブロックで区別する。

形式は [course-format.md](references/course-format.md)。

### 4. 検査して作る
このスキルのフォルダ（SKILL.md のある所）を `<skill>` として：
```
python <skill>/scripts/kz.py validate learning/<講座>/course.json
python <skill>/scripts/kz.py build    learning/<講座>/course.json -o learning/<講座>/index.html
python <skill>/scripts/kz.py book     learning/<講座>/course.json -o learning/<講座>/book.md
```
誤りは必ず直す。警告は直すか、直さない理由を `revisions.md` に書く。

### 5. 渡す
- 学習ページは1枚で完結したHTML。公開できる環境（アーティファクトなど）なら公開し、できなければファイルとして渡す。
- claude.ai のアーティファクトとして公開したら、ページに次の能力を宣言する。記録が端末をまたいで残り、エージェントが直接読めるようになる（宣言が無くてもページはブラウザ保存で動く）：
  `{"db": {"rules": [{"path": "progress", "read": "admin", "write": "admin"}, {"path": "progress/{self}", "read": "interact", "write": "interact"}]}, "user": {}, "downloads": true}`
  記録は `progress/<利用者ID>` の文書に入る。読むときは、そのアーティファクトのデータベースを一覧して取り出し、`progress.json` として保存してから `kz.py next` に渡す。
- 教科書は、文書を作れる環境なら `book.md` を土台に文書にする。` ```diagram ` の所は図にして置く（BURESUTO があれば `add_diagram` に同じ書き方で渡せる）。
- 学習者には、学習ページで学び、続きは「学習ページの記録を読んで続きを」と頼めばよい（データベースが無い環境では『データ』から progress.json を渡す）ことを1〜2文で伝える。
- 改訂したら同じページに再公開する（新しいページを作らない）。`id` とカードIDが同じなら、記録はそのまま続く。

### 6. 続ける（progress.json を受け取ったら、または公開したページのデータベースから読んだら）
```
python <skill>/scripts/kz.py next learning/<講座>/course.json --progress progress.json
```
- `to_write`（今学べるのに授業がまだ無い項目）の授業を書き、`status` を外す。全項目を最初から書かず、地図だけ先に全部作り、授業は学習の進みに合わせて書き足してよい（`status: "planned"`）。
- `struggling`（つまずき）は、授業を書き直すか、`check_prerequisites` に出た前提の項目を見直す。足りない前提があれば項目を足す（知識空間理論の考え方）。
- 学習者の自己説明（`notes`）を読み、誤解があれば次の授業の `callout warn` で扱う。
- `progress.json` は書き換えない。カードIDと項目IDは変えない（復習記録が切れる）。意味を変えるときは新しいIDを作り、`revisions.md` に書く。

## 保存場所
`learning/<講座ID>/`（利用者の指定が優先）：`course.json`、`scope.md`、`revisions.md`、`index.html`、`book.md`。

## 守ること
- 未確認の出典・数値・引用を作らない。架空の数値を実データのように図にしない。
- 学習者が自分で思い出す・説明する機会を奪わない（答えを先に見せない、問いの中に答えを書かない）。
- 実際に作って検査した範囲だけを「できた」と言う。書いていない項目、読めなかった文献は、そうと書く。
