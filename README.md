# romhack-srwf-saturn

セガサターン版『スーパーロボット大戦F』『スーパーロボット大戦F完結編』に、**プロローグ早送り**と**戦闘スキップ**を実装するプロジェクト。

PS版とは別repoで管理し、サターン版FとF完結編はこのrepo内で分ける。

## 現在地

2026-11-05：**BATTLE_SKIP02_TRIAL01**で、Xスキップにダメージ数値・HPバー減少・残りHP・MISS表示を追加。攻撃と反撃を順に表示し、元のゲームの処理で結果を確定する。F・完結編とも新CHDの通常起動から確認し、通常A戦闘とのHP／EN・パイロット・資源の結果一致を確認した。R保持のプロローグ早送りも含む。

- [Fの試験版（Drive）](https://drive.google.com/drive/folders/1GIK_JwOQwuV9L9FIrITPRnrDP91aFxJj)
- [完結編の試験版（Drive）](https://drive.google.com/drive/folders/1V5eC77BESGlyTCLlITJJNWMTwjBmFPJZ)
- [実装・検証・生成手順](reproduction/BUILD_BATTLE_DISPLAY.md)

各タイトル4分割ZIP。全partを同じフォルダに置き、`.zip.001`から展開する。ダウンロード時に余分な`.zip`が付いた場合は元の名前へ戻す。ゲーム内セーブを保存して新CHDを通常起動する。旧ステートには旧コードが含まれる。

Android実機受入と特殊戦闘の網羅確認は残る。BATTLE_SKIP01は結果表示追加前の旧版。

ユーザーの対象環境はAndroid RetroArch／Beetle Saturn。現在の操作はサターンのR・X・A。PS版のDuckStation設定やボタンをサターン版の条件にはしない。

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

[PS版repoのREADME](https://github.com/nabu1979/romhack-srwf-rebuild/blob/main/README.md)と[PS版F完結編の記録](https://github.com/nabu1979/romhack-srwf-rebuild/blob/main/docs/F_FINAL_PORT.md)を機能・試験観点の参考にする。PS版ではマップ上の戦闘結果表示と、BGM速度を保つプロローグ早送りの記録がある。サターン版は独自のSH-2実装と元のSGL描画処理を使用し、PS版のコード・アドレス・GPU処理をそのまま流用していない。
