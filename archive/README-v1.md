# KYOUZAI

学びたい分野を、研究で効果が確かめられた学習法で、体系的に深く身につけるための Agent Skill。

1つの `course.json`（知識の地図＋授業＋復習カード）から、次の2つを作る。

- **学習ページ**（1枚のHTML）：知識地図で全体と現在地を見て、授業（予想 → 図解入りの本文 → 自己説明 → 確認テスト → 地図づくり → まとめ）を受け、間隔反復（FSRS）で復習する。
- **教科書**（Markdown の原稿）：通読用。

| 仕組み | 根拠 |
|---|---|
| 読む前に予想する | 事前テスト効果（メタ分析 g = 0.54） |
| 図と文章を並べる | Mayer のマルチメディア学習の原理 |
| 自分の言葉で説明する | 自己説明（g = 0.55） |
| 思い出す練習を基準まで | 練習テスト・連続的再学習 |
| 概念地図を自分で完成させる | 概念地図（作る g = 0.72、見る g = 0.43） |
| 似た項目を混ぜて見分ける | 交互学習（g = 0.42） |
| 前提がそろった項目を光らせる | 知識空間理論（外縁） |
| 上位項目の復習を前提にも数える | 階層的な間隔反復（Math Academy の FIRe に着想） |

詳しい根拠と文献は `references/learning-science.md`。

## 中身
- `SKILL.md`：エージェント向けの手順
- `references/`：講座データの形式、書き方、図解、学習科学の根拠
- `scripts/kz.py`：検査（validate）、次の手（next）、学習ページ（build）、教科書（book）
- `assets/template.html`：学習ページの本体
- `assets/course.example.json`：3項目の小さな例
- `examples/`：実際の講座

## 使い方（手で動かす場合）
```
python scripts/kz.py validate assets/course.example.json
python scripts/kz.py build assets/course.example.json -o index.html
python scripts/kz.py next assets/course.example.json --progress progress.json
python -m unittest scripts/test_kz.py
```
