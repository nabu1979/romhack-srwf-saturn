# romhack-srwf-saturn

セガサターン版『スーパーロボット大戦F』『スーパーロボット大戦F完結編』に、**プロローグ早送り**と**戦闘スキップ**を実装するプロジェクト。

PS版とは別repoで管理し、サターン版FとF完結編はこのrepo内で分ける。

## 現在地

2026-11-05：原媒体・BIOSを識別し、Beetle SaturnでFの原版プロローグへ到達。開始状態から120frameの保存・復元再実行は全state field・画面一致。[比較基準](f/tests/ORIGINAL_PROLOGUE.md)。早送り・戦闘スキップの実装と配布版はまだない。

ユーザーの対象環境はAndroid RetroArch／Beetle Saturn。入力ボタン・早送り倍率は調査して決める。PS版のDuckStation設定やボタンをサターン版の条件にはしない。

## 入口

- [現在の要件と受入観点](requirements/CURRENT_SCOPE.md)
- [F：調査・実装の入口](f/README.md)
- [F完結編：調査・実装の入口](ff/README.md)
- [証拠と比較試験の記録](evidence/README.md)
- [ビルド・再現・配布情報](reproduction/README.md)

各タイトルのソース・アドレス・媒体識別・試験結果・配布版を分離する。共通コードやツールは、両タイトルで共用できると確認してからまとめる。

## 最初の調査案

Fで原版のプロローグと通常戦闘の流れを確認し、早送り・演出分岐・結果確定の境界を調べる。その後、F完結編でも対応箇所と差分を個別に調べる。この順序は初期案であり、実装済みという意味ではない。

## 参照

[PS版repoのREADME](https://github.com/nabu1979/romhack-srwf-rebuild/blob/main/README.md)と[PS版F完結編の記録](https://github.com/nabu1979/romhack-srwf-rebuild/blob/main/docs/F_FINAL_PORT.md)を機能・試験観点の参考にする。PS版ではマップ上の戦闘結果表示と、BGM速度を保つプロローグ早送りの記録がある。サターン版での成立は未確認で、コード・アドレス・描画処理をそのまま移植する前提にはしない。
