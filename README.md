# romhack-srwf-saturn

セガサターン版『スーパーロボット大戦F』『スーパーロボット大戦F完結編』に、**プロローグ早送り**と**戦闘スキップ**を実装するプロジェクト。

PS版とは別repoで管理し、サターン版FとF完結編はこのrepo内で分ける。

## 現在地

2026-11-05：Fのプロローグ早送り候補を実装し、通常起動・R保持での約6倍進行・解除・自然終了を確認。[試験記録](f/tests/PROLOGUE01.md)、[ビルド手順](reproduction/BUILD_F_PROLOGUE.md)。音声は原版と候補の同一区間でPCM完全一致。[Drive試験版](https://drive.google.com/drive/folders/1q8hSJaA9G0lm839igq2sKUgMqrqnL0Ct)は4分割ZIP・全part読戻し照合済み。戦闘スキップと完結編は未実装。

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
