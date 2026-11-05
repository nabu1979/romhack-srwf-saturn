# romhack-srwf-saturn

セガサターン版『スーパーロボット大戦F』『スーパーロボット大戦F完結編』に、**プロローグ早送り**と**戦闘スキップ**を実装するプロジェクト。

PS版とは別repoで管理し、サターン版FとF完結編はこのrepo内で分ける。

## 現在地

戦闘スキップのHPバー・ダメージ・MISS表示をF／完結編に追加中。[実装・対照試験](reproduction/BUILD_BATTLE_DISPLAY.md)。診断ステートでの表示と戦闘結果一致を確認し、通常起動版への組込みを進めている。下記BATTLE_SKIP01は結果表示追加前の配布版。

2026-11-05：Fのプロローグ早送りと戦闘スキップを統合し、通常起動から第1話のXスキップ・通常Aとの結果一致を確認。[統合試験版（Drive）](https://drive.google.com/drive/folders/1g0eGyTDrO2V7nQnzRvBTsyLS2udABHEe)は4分割ZIP、全part読戻し照合済み。R保持でプロローグ約6倍、戦闘確認でXを新しく押すと演出省略、Aは通常戦闘。[入力試験](f/tests/BATTLE_INPUT.md)・[生成手順](reproduction/BUILD_F_BATTLE.md)。マップ上の専用ダメージ表示、Android実機受入、特殊戦闘の網羅は残っている。

完結編も戦闘スキップとプロローグ早送りを統合し、通常起動から確認。[完結編統合試験版（Drive）](https://drive.google.com/drive/folders/1-akpIeElcwYsjHwL932FNwbsLARzTNfr)。[完結編の状況](ff/README.md)を参照。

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

[PS版repoのREADME](https://github.com/nabu1979/romhack-srwf-rebuild/blob/main/README.md)と[PS版F完結編の記録](https://github.com/nabu1979/romhack-srwf-rebuild/blob/main/docs/F_FINAL_PORT.md)を機能・試験観点の参考にする。PS版ではマップ上の戦闘結果表示と、BGM速度を保つプロローグ早送りの記録がある。サターン版での成立は未確認で、コード・アドレス・描画処理をそのまま移植する前提にはしない。
