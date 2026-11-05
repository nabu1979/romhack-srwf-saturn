# F 戦闘スキップ候補の再現

対象はF Rev B。プロローグ版の手順で作った124byte adapterと組み合わせる。

```sh
PYTHONDONTWRITEBYTECODE=1 python tools/build_battle_probe.py --bin PRIVATE/toolchain/usr/bin --out PRIVATE/battle-production --production
PYTHONDONTWRITEBYTECODE=1 python tools/build_f_battle.py --raw PRIVATE/original.bin --prologue PRIVATE/prologue-probe.bin --battle PRIVATE/battle-production --out PRIVATE/battle-media --write-media
```

原CUEのFILE行だけを新しいdisc.binへ合わせる。`--write-media`を省略すると小さいコードpackageだけを作る。production buildのtrace.binは診断用出力であり、メディアへ組み込まない。IPコードは06003400、battle adapterは06003480、状態は06003700、全体末尾は06003800。native calculation/commitをhookしない。

ここでは入力による演出省略を組み込む。新しいマップ上の数字・ゲージ表示はまだない。特殊武器や全ステージの受入も別途残す。条件外は元入力・元条件関数へ戻す。
