# F Rev B プロローグ版の再現

全入力・生成バイナリは非公開の `private/` 配下で扱う。原BIN/CUEはCHDから抽出したトラック配置を保持する。媒体と出力の識別は [manifest](../f/manifests/prologue01-build.json)。binutils-sh-elf 2.40を使用。

```sh
sh-elf-as --isa=sh2 -big f/src/prologue_probe.s -o PRIVATE/adapter.o
sh-elf-ld -e scroll_adapter -Ttext=0x06003400 PRIVATE/adapter.o -o PRIVATE/adapter.elf
sh-elf-objcopy -O binary --only-section=.text PRIVATE/adapter.elf PRIVATE/adapter.bin
PYTHONDONTWRITEBYTECODE=1 python tools/build_f_prologue.py --raw PRIVATE/original.bin --code PRIVATE/adapter.bin --out PRIVATE/prologue01/disc.bin
```

元CUEをコピーし、FILE行のみdisc.binへ変更する。MODE1/2352、MODE2/2352、AUDIOの3トラックとINDEXを保持する。通常起動確認後、`chdman createcd -i PRIVATE/prologue01/disc.cue -o PRIVATE/prologue01/SRWF_SATURN_PROLOGUE01_TRIAL01.chd -np 2`。

`objcopy`の`.text`指定は必須。デフォルトlinkerの遠方.stack領域をrawへ混入させない。生成コードhashもbuilderが検査する。

[試験記録](../f/tests/PROLOGUE01.md)。戦闘スキップと完結編はこのパッチに含まれない。
