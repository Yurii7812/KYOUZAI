# 設計の根拠：学習科学と視覚化の研究

このスキルの仕組みは、効果が繰り返し確かめられた技法を組み合わせたもの。下の表の「仕組み」は、どの研究をどう使ったかを示す。効果量 g は「処置群が比較群より標準偏差いくつ分よいか」（0.2小・0.5中・0.8大の目安）。

| 技法 | 主な根拠 | このスキルの仕組み |
|---|---|---|
| 検索練習（自分で思い出す） | Dunlosky ら (2013) は10技法のうち練習テストを「有用性・高」と評価。Adesope ら (2017) は118論文・272効果量のメタ分析で、練習テストが再読などより有利と報告 | 授業の最後の確認テスト、復習カード。読み直しより思い出す時間を多くする |
| 分散学習（間隔を空ける） | Dunlosky ら (2013) で「高」 | 復習の日程を FSRS で決める |
| 連続的再学習（基準まで思い出す×間隔を空けて繰り返す） | Rawson & Dunlosky の一連の研究。最初の学習で基準（正解）に達するまで練習し、その後の複数回の間隔を空けたセッションで再び基準まで思い出す | 授業内では各カードを1回正解するまで出す。以後は FSRS の日程で再学習 |
| 事前テスト（読む前に予想する） | 予想問題のメタ分析（Psychonomic Bull. Rev., 2024）で、事前に問われた内容への効果 g = 0.54、問われていない内容への効果はほぼ0 | 授業の最初に1〜3問だけ予想させ、答えは本文の後に開く。本文の核心を問う |
| 自己説明 | Bisra ら (2018) のメタ分析（69効果量）で g = 0.55 | 授業の「なぜ？」の問いに文章で答える。書いた文は記録に残る |
| 交互学習（似たものを混ぜる） | Brunmair & Richter (2019) のメタ分析で全体 g = 0.42。カテゴリ間が似ていて、カテゴリ内がばらつくほど効果が大きい。説明文では効果がはっきりしない | 復習で同じ項目を続けない。似た項目どうしを「どれの例か」で見分けさせるカード（discriminate） |
| 概念地図 | Nesbit & Adesope (2006)：55研究。Schroeder ら (2018)：142効果量で g = 0.58。作る方（0.72）が見る方（0.43）より効果が大きい | 地図で全体と現在地を見せる。授業の最後に、学習者が地図の線のラベルを埋める |
| マルチメディア原理（Mayer） | 言葉＋図は言葉だけより学びやすい。図と言葉を離さない（空間的近接）、要所を目立たせる（信号）、余計な装飾を除く（一貫性）、小分けにする（分割。メタ分析で小〜中の効果） | 図解は関係する本文の直後に置き、ラベルを図の中に書く。1授業＝1項目に分割。装飾的な画像は使わない |
| 例題と熟達反転効果 | 初学者は解き方の手本で学ぶ方がよいが、熟達すると手本は効果を失い、逆効果にもなる（Kalyuga ら 2003; Kalyuga 2007）。手本の手順を少しずつ消す（fading）と移行しやすい | `worked` ブロックは1手ずつ「考えてから開く」。復習カードは手本なしで解かせる |
| 知識空間理論（KST） | Doignon & Falmagne (1985〜)。学習者の状態を「習得した項目の集合」で表し、前提がそろって次に学べる項目の集まり（外縁）を教える。ALEKS で実用化 | 前提関係のグラフから「学べる項目」を計算し、地図で光らせる |
| 階層的な間隔反復 | Math Academy（Skycak）の Fractional Implicit Repetition：上位の項目の練習は前提の項目の暗黙の復習になるので、その分を前提にも割り引いて与え、復習の総数を減らす | 上位項目のカードに正解すると、前提項目のカードに部分的な復習量（credit）を与える（簡易版。本家の式ではない） |
| 自己採点の軽い復習 | Quantum Country / 記憶媒体（Matuschak & Nielsen）：本文に問いを埋め込み、1問を数秒で答えられる小さな問いにする。中央値の回答時間は約6秒 | カードは1つのことだけを問う。書いてから開いて自分で4段階評価 |

## 効率についての考え方
- 時間あたりの学習量を最大にする：読み直し・下線・要約は Dunlosky ら (2013) で「有用性・低」。学習時間の大半を、思い出す・説明する・見分ける・使う活動に使う。
- 新しい授業より復習を先に：期限の来た復習を先に済ませ、残りの時間で地図の外縁から新しい項目を学ぶ。
- 「深く」は項目のレベル（level）を上げて作る：同じ概念でも remember → understand → apply → analyze/evaluate の項目を分け、後の項目が前の項目を requires する。専門性は論争（debate）・原典の論証（argument）・事例（case）の項目で作る。

## 確かさの扱い
- 上の効果量は平均であり、条件によってばらつく（交互学習は特にそう）。特定の講座で同じ効果が出る保証ではない。
- 階層的な credit の式は、このスキル独自の簡易版で、Math Academy の実装を再現したものではない。
- FSRS の既定の重みは多くの利用者のデータから当てはめた値。個人に合わせるには十分な復習記録が要る。

## 文献
- Dunlosky, J., Rawson, K. A., Marsh, E. J., Nathan, M. J., & Willingham, D. T. (2013). Improving students' learning with effective learning techniques. *Psychological Science in the Public Interest, 14*(1), 4–58. https://doi.org/10.1177/1529100612453266
- Adesope, O. O., Trevisan, D. A., & Sundararajan, N. (2017). Rethinking the use of tests: A meta-analysis of practice testing. *Review of Educational Research, 87*(3), 659–701. https://doi.org/10.3102/0034654316689306
- Rawson, K. A., Dunlosky, J., & Sciartelli, S. M. (2013). The power of successive relearning. *Educational Psychology Review, 25*, 523–548.
- Guessing as a learning intervention: A meta-analytic review of the prequestion effect (2024). *Psychonomic Bulletin & Review, 31*, 411–441. https://doi.org/10.3758/s13423-023-02353-8
- Bisra, K., Liu, Q., Nesbit, J. C., Salimi, F., & Winne, P. H. (2018). Inducing self-explanation: A meta-analysis. *Educational Psychology Review, 30*, 703–725. https://doi.org/10.1007/s10648-018-9434-x
- Brunmair, M., & Richter, T. (2019). Similarity matters: A meta-analysis of interleaved learning and its moderators. *Psychological Bulletin, 145*(11), 1029–1052. https://doi.org/10.1037/bul0000209
- Nesbit, J. C., & Adesope, O. O. (2006). Learning with concept and knowledge maps: A meta-analysis. *Review of Educational Research, 76*(3), 413–448.
- Schroeder, N. L., Nesbit, J. C., Anguiano, C. J., & Adesope, O. O. (2018). Studying and constructing concept maps: A meta-analysis. *Educational Psychology Review, 30*(2), 431–455. https://doi.org/10.1007/s10648-017-9403-9
- Mayer, R. E. (2021). *Multimedia Learning* (3rd ed.). Cambridge University Press.
- Rey, G. D., et al. (2019). A meta-analysis of the segmenting effect. *Educational Psychology Review*. https://doi.org/10.1007/s10648-018-9456-4
- Kalyuga, S., Ayres, P., Chandler, P., & Sweller, J. (2003). The expertise reversal effect. *Educational Psychologist, 38*, 23–31.
- Kalyuga, S. (2007). Expertise reversal effect and its implications for learner-tailored instruction. *Educational Psychology Review, 19*, 509–539.
- Doignon, J.-P., & Falmagne, J.-C. (2015). Knowledge spaces and learning spaces. https://arxiv.org/abs/1511.06757
- Skycak, J. (2023). Optimized, individualized spaced repetition in hierarchical knowledge structures. https://justinmath.com/individualized-spaced-repetition-in-hierarchical-knowledge-structures/
- Matuschak, A. Mnemonic medium. https://notes.andymatuschak.org/Mnemonic_medium
- FSRS（Free Spaced Repetition Scheduler）の式：https://github.com/open-spaced-repetition （このスキルの実装は FSRS-5 の公開されている式と既定の重みに基づく簡易版）
