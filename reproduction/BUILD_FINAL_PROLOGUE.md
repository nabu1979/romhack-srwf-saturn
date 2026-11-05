# 完結編プロローグ候補

対象はT-20612G V2.000 / 19980330。F用の固定アドレスは使わない。原CHDを保持し、作業用CUE/BINを `chdman extractcd` で非公開領域へ展開する。

```sh
sh-elf-as --isa=sh2 -big -o PRIVATE/adapter.o ff/src/prologue_probe.s
sh-elf-ld -e scroll_adapter -Ttext=0x06003400 -o PRIVATE/adapter.elf PRIVATE/adapter.o
sh-elf-objcopy -O binary --only-section=.text PRIVATE/adapter.elf PRIVATE/adapter.bin
python tools/build_final_prologue.py --work-raw PRIVATE/work.bin --code PRIVATE/adapter.bin --code-sha256 8ab33e1e0d43773c1276cd60307ef439fcea4ca3929d7d0df5bd77584abec7ad
chdman createcd -i PRIVATE/original.cue -o PRIVATE/SRWFF_SATURN_PROLOGUE01_TRIAL01.chd
chdman verify -i PRIVATE/SRWFF_SATURN_PROLOGUE01_TRIAL01.chd
```

`--work-raw` は使い捨ての展開コピーを直接書き換える。原本を指定しない。コード・原raw SHA-256と全変更箇所のpreimage/EDC/ECCを照合してから書き換える。変更はセクタ2/385/391のみ。IPの読込み長1800、末尾ゼロ領域1400へ124bytes配置。EXE/ディレクトリ/トラックのサイズや位置は変更しない。

診断アダプタの検証は `ff/tests/PROLOGUE01.md`、媒体識別は `ff/manifests/prologue-media01.json`。戦闘スキップはまだ組み込まない。
