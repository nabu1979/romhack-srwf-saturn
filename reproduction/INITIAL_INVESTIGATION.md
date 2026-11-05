# サターン版改修の調査開始（2026-11-05）

F・完結編の原本CHDと実行ファイル0を既存非公開作業領域で発見し、SHA-256を採取した。完結編はPS移植repoのfinal-inputs-20261103.jsonのSS原本・実行ファイルと双方一致する。Fの媒体リビジョンは未確定。

識別の再現：

```sh
python tools/identify_inputs.py --title f --chd PRIVATE/F.chd --executable PRIVATE/F/0 --out f/manifests/inputs.json
python tools/identify_inputs.py --title ff --chd PRIVATE/FF.chd --executable PRIVATE/FF/0 --out ff/manifests/inputs.json
```

既存の非公開環境にはYabause libretroと音源調査用の起動hostがある。ただしhostは入力を常に0とし、coreには音声観測用の変更がある。過去ログはHLE BIOS利用を示し、通常BIOSの検証とは区別する。これをそのまま改修版の受入環境とはしない。ユーザー指定はAndroidのRetroArch／Beetle Saturn。Linux側の調査用Beetle Saturn coreを公式buildbotから取得した（SHA-256: a9d351a7fa7e14eee80dfac012bcf0a282c798ea7c0da82f1ba85434168b5610）。Android版との同一バージョンは未照合。本人提供のsega_101.binをDriveから取得し、日本版BIOSのMD5と一致を確認。Beetle Saturnで媒体とBIOSを読み込めた。詳細はf/manifests/environment.json。

次はF原版のプロローグへ操作入力で到達し、ゲームの演出更新と音声更新の境界をSH-2コードと状態で照合する。起動hostを操作・状態採取可能にしてから、通常と早送り候補の比較を行う。戦闘は演出分岐と結果確定を別々に追い、通常処理を一度だけ通す。PSの固定アドレスを流用しない。

現時点でサターン版パッチは未作成。媒体ハッシュの確認を実行時検証とは数えない。原本・抽出コード・状態・画像は非公開のまま保持する。
