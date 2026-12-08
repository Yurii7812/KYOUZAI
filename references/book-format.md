# 教科書の原稿形式

book.json: title, subtitle（任意）, scope（任意）, chapters 配列。各章には id（英小文字・数字・ハイフン）, number（正整数、重複不可）, title, status（planned / draft / ready）, file（planned以外で必須、manifestからの相対パス）。

章Markdownでは ## 節、### 小節、段落、**強調**、インラインコード、HTTPS/HTTPリンク、単純な箇条書き・番号リスト、引用、表を使用する。生HTMLや一般的なMarkdown拡張は実行しない。章タイトルはmanifestに記載する。

図は JSON の fenced block:
```diagram
{"kind":"flow","caption":"情報の移り変わり","items":[{"title":"入力","text":"資料を読む"},{"title":"処理","text":"自分の言葉で説明する"}],"links":["解釈"]}
```

kind: flow, cycle, compare, hierarchy, timeline。itemsは2〜8個、titleとtextが必須。linksは隣接項目間のラベル（任意、項目数−1個）。cycleにはreturnを追加できる。hierarchyは先頭を親とする一段の階層。図番号は章内で自動採番する。複雑な数式・多階層図・精密グラフは今版の範囲外であり、必要時に図を分割するか組版機能を拡張する。
