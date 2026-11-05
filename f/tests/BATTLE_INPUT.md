# 戦闘入力プローブ

2026-11-05。私有ステート上の診断であり、配布CHDには未搭載。map上の数字・ゲージ表示も未接続。

## 操作と境界

反撃確認の先頭項目、および移動前の自軍最終確認で、ボタンを一度離してからSaturn Xを単独で新しく押すと省略する。libretro mask2がSaturn X、ゲームheldは0040。通常のAは保持する。

反撃は51/01（operand2022c16a）、menu11の選択0、合成入力なし、VM深さ6と末尾return20230007を検査。自軍は52/00（operand2022c1c9）、深さ1、return2022b881を検査。元の入力関数を一度だけ呼ぶ間、反撃はpressed、自軍はheldをAへ置換して戻す。元関数の受付戻り値も検査する。

D0/02の元関数を呼んでから、同じVMの深さと保存したreturn prefixが一致する一回だけ分岐条件を変更。計算や結果確定を再実装しない。対象外の52/00はプロローグ版のadapterへ戻し、R早送りを保持する。

## 実行結果

- 反撃X：受付・省略・計算・確定が各1。Aは受付・省略0、計算・確定各1。計算直後160byte、全unit/actor tableが一致。
- Xを既に押している状態から入る：受付0、省略0。原版のX-heldステートを使い、新しいX押下と区別した。
- 反撃メニューの武器項目でX：受付0、省略0、計算0。
- X+A同時押し：省略0。Aによる通常戦闘へ進む。
- 移動前自軍X：受付・省略・計算・確定が各1。残HP1210の敵を撃墜してマップへ戻る。A対照と計算直後160byte、全unit table、pilot block1536byte、低RAM先頭1440byteが一致。

## 点滅位相を戦闘差と誤認しない

自軍戦闘後のactor0 +3 bit6だけが最初の採取点では異なった。原描画関数060489ae〜06048a06はカーソル下actorのbit6を周期的に反転させる。無入力12frame刻みで88→c8→c8→88→c8を観測し、48frame後に通常側の位相（caef1=04）と一致した。これはHP・行動回数の変更ではない。bitを強制補正するパッチは加えない。

## 再現

```sh
python tools/build_battle_probe.py --bin PRIVATE/toolchain/usr/bin --out PRIVATE/input-build
python tools/inject_battle_input.py --state PRIVATE/fresh-prompt.state --build PRIVATE/input-build --out PRIVATE/input-start.state
python tools/inspect_battle_trace.py PRIVATE/after.state --trace-base 0x06003c00 --out PRIVATE/after.json
```

元のPROLOGUE01から到達したステートを使用。既知のinput01診断が入った私有コピーのみ `--replace-input01` で既知imageと表を照合して置換できる。これは元媒体や原本セーブの改変ではない。旧probeがあれば無条件で消してよいという仕組みにはしない。

移動後攻撃、MISS・防御・特殊戦闘、表示部品、通常起動への組込み・Android受入は残る。

## input03 の追加確認

移動後攻撃の同じoperand・深さ1でreturn2022b7a1を実際に採取し、許可callerへ追加した。X/A双方で計算・確定各1、計算直後160byte・全unit table・pilot block・低RAM先頭1440byteが一致。120mm機関砲の弾数は2020002aで20→19、双方一致。

防御は双方HP7000→6723。回避を選んだ別の対照は原計算でMISSになり、双方HP7000を保持。人工的な結果の書換えはしていない。これらも同じ資源・pilot blockが一致。[input03識別](../manifests/battle-input03.json)。

input03の通常起動候補はIPの未使用領域内にprologue124byteとbattle544byte、状態用領域を配置する。領域末尾06003800、元IPロード長1800のまま。メディア変更は4セクタ、通常の計算・確定関数を置換しない。追加RAMやCPU速度変更は不要。通常起動の通し確認と配布前の照合を進める。

## 統合試験版の配布

SRWF_SATURN_BATTLE_SKIP01_TRIAL01 をDriveへ配布。ZIP CRC・内包CHD SHA-256・アップロード後4partの全バイト読戻しを照合した。既定のData only設定では通常起動、プロローグ、スーパー系第1話のマジンガー動画終了からマップ復帰まで確認。Android実機と全ステージは未検証。
