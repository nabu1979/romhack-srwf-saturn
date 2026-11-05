# サターン版F完結編

## 現在地

原版の通常起動とプロローグをBeetle Saturn 1.32.1 / Data onlyで確認。Fとの対応箇所を解析し、プロローグ早送りを媒体へ組み込み、通常起動・R保持・解除・自然終了・A終了を確認。[初期対応表](analysis/INITIAL_MAPPING.md)・[診断手順](tests/PROLOGUE01.md)。戦闘スキップは未実装。

[プロローグ試験版のDriveフォルダ](https://drive.google.com/drive/folders/1wjSZ-Y45O5hIZuGp6vhTFwMcDPGfkbXU)・[配布識別情報](manifests/prologue01-drive.json)・[ビルド手順](../reproduction/BUILD_FINAL_PROLOGUE.md)。診断対照600framesのPCMは原版と完全一致。Android実機は未確認。

## 最初に確認すること

1. 完結編固有の媒体を識別し、原版のプロローグ・開始経路・通常戦闘を記録する。
2. Fで調べた処理に対応する箇所を確認し、引数・状態・結果確定・表示の差を調べる。
3. 完結編の早送りと戦闘スキップを実装・比較する。Fの成功だけで完結編を確認済みにはしない。

初期調査はFから始める案だが、完結編も実装対象。共通化は実データと動作を照合してから判断する。

## この配下で管理するもの

調査が進んだ時点で、ソースは `src/`、アドレスと呼出経路は `analysis/`、媒体・ビルド・配布版の識別情報は `manifests/`、比較結果は `tests/` に置く。これらは予定先で、現時点では未作成。

[共通要件](../requirements/CURRENT_SCOPE.md)・[記録方法](../evidence/README.md)・[再現情報](../reproduction/README.md)・[F](../f/README.md)
