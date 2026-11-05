# サターン版F

## 最新版：BATTLE_SKIP02_TRIAL01

Xスキップ時にダメージ・MISS・HPバー減少・残りHPを表示し、反撃があれば続けて表示する。[F用Drive試験版](https://drive.google.com/drive/folders/1GIK_JwOQwuV9L9FIrITPRnrDP91aFxJj)。[共通実装と確認範囲](../reproduction/BUILD_BATTLE_DISPLAY.md)・[通常起動からの対照結果](manifests/battle-display-cold01.json)。下記BATTLE_SKIP01の記録は表示追加前の履歴。


## 現在地

プロローグ早送り候補を実装。Rを押している間、本文スクロールを約6倍にする。通常起動・解除・自然終了を確認。[解析](analysis/PROLOGUE.md)・[試験](tests/PROLOGUE01.md)・[生成手順](../reproduction/BUILD_F_PROLOGUE.md)。戦闘スキップは私有ステートで反撃・移動前攻撃のX受付と通常A対照まで確認。[入力試験](tests/BATTLE_INPUT.md)。移動後攻撃・防御・回避も通常Aと比較し、通常起動する媒体への組込みまで完了。専用のマップ上ダメージ表示は未実装。

[統合試験版](https://drive.google.com/drive/folders/1g0eGyTDrO2V7nQnzRvBTsyLS2udABHEe)・[配布識別情報](manifests/battle-skip01-drive.json)・[通常起動試験](manifests/battle-cold01.json)。既定のData only設定でもスーパー系第1話の動画終了・マップ復帰を確認。Androidでの受入は未確認。

## 最初に確認すること

1. 対象媒体を識別し、原版を起動してプロローグの範囲と既存操作を記録する。
2. プロローグの進行・描画・音・終了処理の境界を調べる。
3. 通常戦闘の確認入力、計算、演出分岐、結果確定、マップ復帰を追う。
4. 早送りと戦闘スキップを個別に検証し、統合後も比較する。

## この配下で管理するもの

調査が進んだ時点で、ソースは `src/`、アドレスと呼出経路は `analysis/`、媒体・ビルド・配布版の識別情報は `manifests/`、比較結果は `tests/` に置く。

F完結編の固定アドレスや検証結果とは区別する。

[共通要件](../requirements/CURRENT_SCOPE.md)・[記録方法](../evidence/README.md)・[再現情報](../reproduction/README.md)・[F完結編](../ff/README.md)
