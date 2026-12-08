# 講座データの形式（course.json と progress.json）

講座は1つの `course.json` が本体。学習ページ（`index.html`）と教科書（`book.md`）は、どちらもここから作る投影である。学習の記録は学習ページが `progress.json` として書き出し、エージェントはそれを読んで次の手を決める。

`python <skill>/scripts/kz.py validate course.json [--progress progress.json]` で検証する。誤りは必ず直す。

## course.json

```json
{
  "id": "knowledge-integration",          // 英数字とハイフン。進み具合の保存キーにもなるので変えない
  "title": "知識の統合と統合的認知",
  "version": "1",                         // 項目IDの意味を変えたら上げ、revisions.md に書く
  "language": "ja",
  "goal": "この講座で何ができるようになるか（1〜3文）",
  "audience": "前提とする学習者（例：大学教養程度、心理学は未修）",
  "chapters": [ { "id": "C1", "title": "…", "summary": "1〜2文" } ],
  "items": [ … ],
  "relations": [ … ],
  "sources": [ … ]
}
```

### items[]（知識項目）
1つの項目は「1回の学習で身につけられる、観察できる到達目標」。概念名ではなく能力で書く。

| キー | 必須 | 内容 |
|---|---|---|
| `id` | ○ | 安定したID（例 `K07`）。一度使ったら意味を変えない |
| `title` | ○ | 短い名前（地図に出る。全角15字以内が目安） |
| `chapter` | ○ | `chapters[].id` |
| `objective` | ○ | 到達目標。「〜を説明できる」「〜を区別できる」「〜に適用できる」 |
| `level` | | `remember` `understand` `apply` `analyze` `evaluate` `create`（改訂版ブルーム分類） |
| `kind` | | `concept` `fact` `method` `argument` `debate` `skill` `case` |
| `requires` | | 確定した前提（AND）の項目ID。これだけが学習順・復習の波及に使われる |
| `evidence` | | 主張の確かさ：`empirical`（実証）`theory`（理論）`philosophy`（哲学的議論）`hypothesis`（仮説・本講座の推測） |
| `sources` | | `sources[].id` の配列 |
| `status` | | `ready`（既定）か `planned`。`planned` は地図に載るが授業がまだ無い項目で、`lesson` と `cards` を省ける |
| `lesson` | ○ | 下記（`planned` なら不要） |
| `cards` | ○ | 復習カード。1項目に2〜6枚（`planned` なら不要） |

### lesson（1項目の授業）
学習ページは次の順で出す。順番は学習科学の根拠に基づく（references/learning-science.md）。

```json
"lesson": {
  "pretest": [ { "q": "読む前に答えを予想する問い", "a": "正解（本文を読んだ後に開く）" } ],
  "hook": "なぜこれを学ぶか、1〜2文",
  "blocks": [ … ],
  "explain": [ "自己説明の問い（なぜ／どうして〜か）" ],
  "summary": "要点を2〜4文で",
  "map": { "center": "K07", "links": [ { "from": "K07", "to": "K03", "label": "具体例になる" } ], "blanks": 2 }
}
```

`blocks[]` の種類：

| type | キー | 用途 |
|---|---|---|
| `text` | `md` | 本文。軽いMarkdown（`**強調**`、`` `語` ``、`- 箇条`、空行で段落、`$…$` は使わない） |
| `diagram` | `kind` `title` `text` `note` | 図解。書き方は references/visual-design.md。本文の**直後**に置く（空間的近接） |
| `example` | `title` `md` | 具体例 |
| `nonexample` | `title` `md` | 当てはまらない例（境界を示す） |
| `worked` | `title` `problem` `steps[]` `answer` | 解き方の手本。学習ページでは1手ずつ「考えてから開く」形にする |
| `compare` | `title` `columns[]` `rows[][]` | 似た概念の比較表（交互学習の土台） |
| `callout` | `tone`（`key` `warn` `note` `debate`）`md` | 要点・よくある誤解・注意・論争 |
| `source` | `ids[]` `md` | ここで使った出典と、どこまで確かか |

`map`：学習者が自分で概念地図を完成させる課題。`links` のうち `blanks` 本のラベルを隠し、選択肢から選ばせる（概念地図は「見る」より「作る」方が効果が大きい）。

### cards[]（復習カード）
1枚で1つのことだけを問う（小さく、正確で、毎回同じ答えになる問い）。

| type | キー | 採点 |
|---|---|---|
| `qa` | `q` `a` `explain` | 書いてから答えを開き、自分で4段階評価 |
| `cloze` | `text`（`{{…}}` が穴）`explain` | 同上 |
| `mcq` | `q` `choices[]` `answer`（0始まり）`explain` | 自動採点。誤りの選択肢は典型的な誤解にする |
| `discriminate` | `q`（事例） `choices[]`（項目名） `answer` `explain` | 「どの概念の例か」。似た項目どうしを混ぜて出す交互学習用 |
| `explain` | `q` `a`（模範の要点）`explain` | 長めの説明・応用。自分で評価 |

全カード共通で `id`（例 `K07-2`、講座内で一意・不変）と `level` を付けてよい。

### relations[]（概念どうしの意味の線）
前提ではない、意味の関係。地図に点線で出る。

```json
{ "from": "K03", "to": "K07", "label": "の特殊な場合", "kind": "part_of" }
```
`kind`：`causes` `part_of` `example_of` `contrast` `supports` `challenges` `analogy` `related`。`label` は「from ＿ to」と読める短い言葉にする（命題としての概念地図）。

### sources[]
```json
{ "id": "S1", "citation": "著者 (年). 題. 誌名, 巻, 頁.", "url": "https://doi.org/…", "access": "read_full|read_partial|abstract_only|secondary|toc_only", "note": "何を確かめたか" }
```
`access` は実際に読んだ範囲。要旨しか読んでいない文献を、本文を読んだかのように使わない。

## progress.json（学習ページが書き出す）

```json
{
  "course": "knowledge-integration", "course_version": "1", "exported": "2026-12-09T10:00:00+09:00",
  "items": { "K07": { "state": "learned", "started": "…", "learned": "…" } },
  "cards": { "K07-2": { "S": 3.2, "D": 5.1, "last": "…", "due": "…", "reps": 2, "lapses": 0, "credit": 0.4 } },
  "log": [ { "t": "…", "card": "K07-2", "item": "K07", "g": 3, "R": 0.86, "kind": "review" } ],
  "notes": { "K07": { "explain": ["自己説明で書いた文"], "pretest": ["予想"] } }
}
```

- `state`：`new` → `learning`（授業を開始）→ `learned`（授業の確認テストを基準まで通過）。
- `g`：1=もう一度、2=難しい、3=できた、4=簡単。
- `credit`：上位の項目を復習したときに受け取った暗黙の復習量（references/learning-science.md の階層的な間隔反復）。
- `log` は追記のみ。エージェントは書き換えない。

`python <skill>/scripts/kz.py next course.json --progress progress.json` で、今日の復習数・学べる項目（前提をすべて学んだ未学習項目）・授業を書くべき項目（`to_write`：学べるのに `planned` の項目）・つまずいている項目を出す。
