# 完結編 戦闘スキップ統合版

対象はT-20612G V2.000 / 19980330。原CHDを保持し、使い捨ての非公開CUE/BINへ展開してから実行する。`--work-raw` はその展開コピーを直接書き換える。

```sh
python tools/build_battle_probe.py --bin PRIVATE/toolchain/usr/bin --out PRIVATE/production --title ff --production
python tools/build_final_battle.py --work-raw PRIVATE/disc.bin --prologue PRIVATE/prologue-adapter.bin --battle PRIVATE/production --out PRIVATE/package --write-media
chdman createcd -i PRIVATE/disc.cue -o PRIVATE/SRWFF_SATURN_BATTLE_SKIP01_TRIAL01.chd
chdman verify -i PRIVATE/SRWFF_SATURN_BATTLE_SKIP01_TRIAL01.chd
```

プロローグadapterの生成は[プロローグ手順](BUILD_FINAL_PROLOGUE.md)を参照。`--write-media`を省略すれば、小さいIP packageと識別JSONのみ生成する。

IP 06003400にプロローグ、06003480に戦闘入力、06003700に状態を配置し、末尾06003800を超えない。原IPの読込み長1800は不変。媒体変更は3セクタ（2/385/391）。各preimageとEDC/ECC、原raw・adapterのSHA-256を照合する。EXE・ディレクトリ・トラック位置は変更しない。`trace.bin`は生成されるが配布媒体には入れず、native計算060692a8・確定0606a66cへのディスパッチは元のまま。

操作は戦闘確認で新しくXを押すと演出省略、Aは通常戦闘。プロローグR保持早送りも併存する。専用のマップダメージ表示は未実装。
