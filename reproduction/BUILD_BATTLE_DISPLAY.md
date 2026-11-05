# 戦闘スキップの結果表示：BATTLE_SKIP02_TRIAL01

2026-11-05。F・完結編とも通常起動で確認した試験版をDriveへ配布。ユーザーから「PS版のようにHPバーと減少値を表示する」指示を受け、F・完結編に共通のSH-2表示処理を追加した。既存のBATTLE_SKIP01配布版にはこの表示はない。

## 方式

- 確認画面のXで受け付けた戦闘だけを対象とし、VM位置・呼出しスタックと入力側が保存した所有者を照合する。
- 元の戦闘計算が終わり、結果確定に入る直前で協調的に待機する。対象のダメージ／MISS、HPバー、残りHPを104フレーム表示し、反撃があれば次に表示する。防御・回避など反撃しない選択、先制での撃破では反撃表示を省略する。
- HPを表示用に書き換えない。元の結果確定処理を最後に呼ぶ。ダメージの再計算も行わない。
- 元のSGLコマンド登録関数を使い、毎フレームの描画プールに矩形を登録する。独自VRAM、パレット、持続的なゲーム用スプライト領域は書き換えない。文字は自作3×5字形。
- 描画先は対象ユニットの元の座標。画面端では表示枠を収める。背景・バー・文字をユニットより前に描き、数字がユニットの絵に隠れないようにする。
- 描画プールの残量を確認し、容量不足では書き込まず待機時間を進める。`capacity_faults` に記録し、永続的な待機にはしない。確認したケースでは0。
- IP読込量を0x1800から0x2000へ拡張する設計。表示コードは0x06003800、状態は0x06003f00、上限はEXE0の開始0x06004000。両タイトルの通常起動後にコードの読込と既存アダプターの一致を確認済み。

## 現在の検証

[状態比較記録](../evidence/BATTLE_DISPLAY_STATE04.json)。Beetle Saturn 1.32.1、標準のData-only cache設定。完結編の移動後攻撃、移動前攻撃、敵攻撃、防御、回避と、HP=1を与えた撃破の対照試験、Fの敵攻撃を確認した。攻撃・反撃・MISSの画面を非公開で確認。

ユニット・パイロット・資源は各対照と一致。Fは表示による208フレームを揃えて同じVM位置で比較。撃破ケースのアクター表のみカーソル点滅に伴う1バイト差がある。他のケースはアクター表も一致。

この表は診断用ステートへの注入試験。通常起動からの追加確認は次節を参照。Android受入、全ての特殊戦闘の確認済みを意味しない。PS版の表示機能を合わせる実装であり、元のPS用GPU処理や字形をそのまま移植したものではない。

## 通常起動からの確認と配布

- F：新CHDを最初から起動し、第1話の敵攻撃で770ダメージ、反撃484ダメージを表示。通常Aとのユニット・アクター・パイロット・資源表がすべて一致。[記録](../f/manifests/battle-display-cold01.json)。
- 完結編：新CHDを起動し、32 KiBのゲーム内バッテリーセーブだけを読み込んでマップへ進行。移動後攻撃1009、反撃1380を表示。通常Aとのユニット・パイロット・資源表が一致。アクター表の差はカーソル点滅bitのみ。[記録](../ff/manifests/battle-display-cold01.json)。
- 古いエミュレータ実行状態は冷間起動試験に読み込まない。A/X比較のための再読込は、新CHDで生成した確認画面のステートに限る。
- 表示後のマップ・次の確認画面に表示枠が残らないことも画面で確認。既存のプロローグ／入力コードはバイト一致。
- 原本rawの変更前ハッシュ・変更バイト・EDC/ECC、CHD整合性、再抽出rawの全体ハッシュを照合。[F媒体](../f/manifests/battle-display-media01.json)／[完結編媒体](../ff/manifests/battle-display-media01.json)。
- ZIP CRCと展開CHDを検査し、Driveの全partを読み戻してSHA-256を照合。[F配布](../f/manifests/battle-skip02-drive.json)／[完結編配布](../ff/manifests/battle-skip02-drive.json)。

通常Aとの比較は次のツールで再計算できる。Fでは`--title f`を使用する。

```sh
python tools/compare_battle_display_states.py --title ff \
  --result "$PRIVATE/new-build-x.state" --control "$PRIVATE/new-build-a.state"
```

## ビルド

既存のチェック済み1 KiB統合IPアダプター（各タイトルのBATTLE_SKIP01）を指定する。SH-2 GCC/binutilsが必要。

```sh
python tools/build_battle_display.py --bin "$SH_BIN" --title ff \
  --combined "$PRIVATE/final-combined01/ip-adapter.bin" \
  --out "$PRIVATE/display-ff04"
python tools/build_display_media.py --raw "$PRIVATE/original.bin" \
  --adapter "$PRIVATE/display-ff04" --out "$PRIVATE/candidate.bin"
```

Fは`--title f`とFの統合アダプター・原本rawを使う。媒体はハッシュ、各変更前バイト、セクターEDC/ECCを確認してから変更する。`--in-place`は原本CHDから作った使い捨ての非公開raw抽出に限る。CHD生成、整合性・再抽出照合、ZIP検証、Drive読戻しは従来どおり別工程。

`inject_battle_display.py`は診断専用。冷間起動の代用にしない。
