# サターン版F完結編

## 現在地

プロローグ早送りと戦闘スキップを統合。戦闘確認で新しくXを押すと演出を省略し、Aは通常戦闘。プロローグはR保持で約6倍。

通常起動から第34話で動作確認し、同一状態からのX/Aで計算結果・戦闘後のユニット情報が一致した。移動前/移動後攻撃、反撃、防御、回避を比較済み。[解析](analysis/BATTLE_SKIP.md)・[試験](tests/BATTLE_INPUT.md)・[ビルド手順](../reproduction/BUILD_FINAL_BATTLE.md)。Android実機、全ステージ・特殊武器の網羅、専用のマップダメージ表示は残っている。

新しい統合版は [SRWFF_SATURN_BATTLE_SKIP01_TRIAL01（Drive）](https://drive.google.com/drive/folders/1-akpIeElcwYsjHwL932FNwbsLARzTNfr)。[配布識別情報](manifests/battle-skip01-drive.json)にサイズ・ハッシュ・読戻し結果を記録。旧 `PROLOGUE01` は戦闘スキップを含まない。

## 最初に確認すること

1. 完結編固有の媒体を識別し、原版のプロローグ・開始経路・通常戦闘を記録する。
2. Fで調べた処理に対応する箇所を確認し、引数・状態・結果確定・表示の差を調べる。
3. 完結編の早送りと戦闘スキップを実装・比較する。Fの成功だけで完結編を確認済みにはしない。

初期調査はFから始める案だが、完結編も実装対象。共通化は実データと動作を照合してから判断する。

## この配下で管理するもの

調査が進んだ時点で、ソースは `src/`、アドレスと呼出経路は `analysis/`、媒体・ビルド・配布版の識別情報は `manifests/`、比較結果は `tests/` に置く。これらは予定先で、現時点では未作成。

[共通要件](../requirements/CURRENT_SCOPE.md)・[記録方法](../evidence/README.md)・[再現情報](../reproduction/README.md)・[F](../f/README.md)
