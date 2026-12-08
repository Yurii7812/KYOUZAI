# KYOUZAI 2.0

体系的に学ぶための、普通の教科書に近い静的HTML教材を作成するAgent Skill。本文、適切な図、少数の問いと解答、出典を中心とする。

- [SKILL.md](SKILL.md)：AIが教材を調査・構成・執筆・点検する手順
- [原稿形式](references/book-format.md) / [設計根拠](references/textbook-design.md)
- [試読用の教科書HTML](examples/knowledge-integration/index.html)：第1・7章。残りは未執筆。
- Node.js 18以上、依存パッケージなし。

```sh
node scripts/book.mjs examples/knowledge-integration/book.json -o examples/knowledge-integration/index.html
node --test scripts/test_book.mjs
```

ブラウザで index.html を開く。外部サービスやJavaScriptは不要。旧教材・学習記録は保存し、旧インタラクティブ版は examples/knowledge-integration/legacy-index.html に残した。旧スキルは archive/SKILL-v1.md（参照パスは元の配置を基準とする）。
