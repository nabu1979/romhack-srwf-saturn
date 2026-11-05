# 完結編プロローグ 診断手順

原版CHDをBeetle Saturn 1.32.1 / Data onlyで起動し、3600frames、Start 5、release 90、A 5、release 780でプロローグのステートを保存した。Saturn Aはlibretro B mask1、RはR2 mask8192。

`ff/src/prologue_probe.s` をSH-2 big endianでassembleし06003400へlink、objcopyの `.text` のみを抽出。`tools/inject_final_prologue_probe.py` で私有ステートに注入する。原表のnativeポインタとコード配置先のゼロを確認し、両SH-2のcache tagを無効化する。

原版の無入力600framesと、同じ開始ステートへ注入したR保持600framesを比較する。全体の実行速度や音声更新は早めず、スクロールnativeだけ最大6回呼ぶ。音声PCM比較、R解除、自然終了を別途記録する。ステート注入は通常起動する配布媒体の試験ではない。

## 診断結果

600framesで原版の残数730→663、R保持は730→328（67回対402回、6倍）。PCM 442282 stereo sampleframesは完全一致。Rを離した120framesで残数328→315に戻り、再びR保持で残数0から主人公確認へ自然終了した。[数値と識別情報](../manifests/prologue-diagnostic01.json)。

## 通常起動用媒体

3セクタを変更した媒体からData only設定で新規起動し、同じ操作列で早送り・解除・自然終了を確認。原版ステートの注入は行っていない。RAM内124byteコードの一致も照合。Aを5frames入力した後600framesで主人公確認へ移ることも確認した。[通常起動の識別情報](../manifests/prologue-cold01.json)。生成CHDのverifyと再展開raw SHA-256一致も確認。Androidでの受入は未確認。

配布ZIPはCRCと内包CHD SHA-256を照合し、Driveアップロード後の4part全バイト読戻しも一致した。配布名はSRWFF_SATURN_PROLOGUE01_TRIAL01。
