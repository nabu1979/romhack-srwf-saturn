# romhack-srwf-saturn

セガサターン版『スーパーロボット大戦F』『スーパーロボット大戦F完結編』に、**プロローグ早送り**と**戦闘スキップ**を実装するプロジェクト。

PS版とは別repoで管理し、サターン版FとF完結編はこのrepo内で分ける。対象環境はAndroid RetroArch／Beetle Saturn。操作はサターンのR・X・Aであり、PS版のDuckStation設定やボタンをサターン版の条件にはしない。

## 現在の状態

| 対象 | 現行基準 | 確認済み範囲 | 残件 |
|---|---|---|---|
| SS版F | `BATTLE_SKIP02_TRIAL01` | Xスキップ（ダメージ・HPバー・残りHP・MISS表示）、攻撃と反撃の順次表示、Rプロローグ早送り、新CHD通常起動、通常A戦闘とのHP／EN・パイロット・資源の結果一致 | Android実機受入、特殊戦闘の網羅確認 |
| SS版F完結編 | `BATTLE_SKIP02_TRIAL01` | 同上 | Android実機受入、特殊戦闘の網羅確認 |

- 試験媒体は非公開配布物としてrepo外で管理する。場所・URL・Drive IDはこのrepoに書かない。媒体の識別は版名、サイズ、SHA-256で行う。
- 各タイトルとも4分割ZIPで、全partを同じフォルダに置き、`.zip.001`から展開する。ダウンロード時に余分な`.zip`が付いた場合は元の名前へ戻す。
- ゲーム内セーブを保存して新CHDを通常起動する。旧ステートには旧コードが含まれるため、現行版の検証には使わない。
- `BATTLE_SKIP01`は結果表示追加前の旧版、`PROLOGUE01`は戦闘スキップを含まない旧版である。

実装・検証・生成手順は[戦闘表示ビルド記録](reproduction/BUILD_BATTLE_DISPLAY.md)を参照する。

## 権利とprivate入力

このrepoには、原作ディスクイメージ、抽出素材、BIOS、改修媒体、セーブデータ、savestateを含めない。ビルドと検証に必要なbinaryは、記録されたSHA-256に一致するものをGit外から別途供給する。配布物の保管場所もrepoには記載しない。

自作コードとドキュメントのライセンスは未決定であり、このREADMEは利用許諾を与えるものではない。

## 入口

- [現在の要件と受入観点](requirements/CURRENT_SCOPE.md)
- [F：調査・実装の入口](f/README.md)
- [F完結編：調査・実装の入口](ff/README.md)
- [証拠と比較試験の記録](evidence/README.md)
- [ビルド・再現・配布情報](reproduction/README.md)

各タイトルのソース・アドレス・媒体識別・試験結果・配布版を分離する。共通コードやツールは、両タイトルで共用できると確認してからまとめる。

## リポジトリ構成

| パス | 役割 |
|---|---|
| `common/src/` | F・F完結編で共用できると確認した共通実装 |
| `f/` | SS版F固有の解析、ソース、試験、媒体・配布識別情報 |
| `ff/` | SS版F完結編固有の解析、ソース、試験、媒体・配布識別情報 |
| `evidence/` | 証拠と比較試験の記録 |
| `reproduction/` | ビルド・再現・配布情報と工程別手順 |
| `requirements/` | 現在の要件と受入観点 |
| `tools/` | 解析、媒体組立、注入、検証用ツール |

## 参照

[PS版repoのREADME](https://github.com/nabu1979/romhack-srwf-rebuild/blob/main/README.md)と[PS版F完結編の記録](https://github.com/nabu1979/romhack-srwf-rebuild/blob/main/docs/F_FINAL_PORT.md)を機能・試験観点の参考にする。PS版ではマップ上の戦闘結果表示と、BGM速度を保つプロローグ早送りの記録がある。サターン版は独自のSH-2実装と元のSGL描画処理を使用し、PS版のコード・アドレス・GPU処理をそのまま流用していない。
