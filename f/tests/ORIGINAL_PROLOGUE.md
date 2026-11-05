# 原版プロローグの比較基準

2026-11-05、提供された日本版BIOSを使用して、Linux側のBeetle Saturn v1.32.1で原版Fを起動。SEGAロゴ、タイトル、Startメニュー、炎背景の「プロローグ」表示まで確認した。ゲームパッチはまだない。

識別情報は[環境](../manifests/environment.json)、[原媒体](../manifests/inputs.json)、[操作と採取hash](../manifests/original-prologue.json)。ユーザーの対象はAndroid RetroArch / Beetle Saturnであり、Linuxホストの確認をAndroidでの受入と同一扱いしない。

調査ホストはcore登録の既定オプションを返し、入力・画面・ステート保存を行う。今回の到達記録のみCPU cacheをfullに指定。初期の暗転画像は過渡状態だったため、data-onlyが起動不能、またはfullが必須とは結論しない。

プロローグ開始ステートから無入力120frameを二度実行し、全ステートsection/fieldとスクリーンショットが一致。保存と復元による比較の再現性を確認した。WorkRAMHは16bit little-endian格納で、byte pairを反転するとロード済み実行ファイルの0x06004000/0x06004100/0x06008000各64byteが原ファイルと一致する。コードの解析時にホストのbyte順を混同しない。

再現用hostのビルド（libretro.hはlibretro公式ヘッダー）：

```sh
cc -O2 -I LIBRETRO_INCLUDE tools/beetle_probe.c -ldl -o PRIVATE/beetle_probe
SATURN_CACHE=full PRIVATE/beetle_probe PRIVATE/mednafen_saturn_libretro.so PRIVATE/F.chd PRIVATE/system PRIVATE/run
```

stdinへ`run FRAME_COUNT JOYPAD_MASK`、`shot PRIVATE/IMAGE.ppm`、`save PRIVATE/STATE`、`load PRIVATE/STATE`、`quit`を送る。今回Startはmask8、決定はmask1。runの報告frame/sample数はhost側の累計であり、load後に巻き戻らない。ゲーム状態は保存ステート自身で比較する。

次は原版のlocal script/演出更新呼出を特定し、音声更新と分けて早送り候補を作る。戦闘スキップの解析・実装・受入も未完了。
