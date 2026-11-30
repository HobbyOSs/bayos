# フォント（SHGOTH12.UF5）について

BayOS は起動時にフロッピーから `SHGOTH12.UF5` を読み、文字を描くときに使います。このファイルが無いと、文字が正しく描けません。

フォントは東雲ゴシック12（/efont Project）です。12ドットで作られたフォントなので、輪郭フォントを12ドットへ縮めたものより読みやすくなります。東雲フォントは Public Domain で配られており、改造、他の形式への変換、組み込み、再配布ができます。

フォントのデータ自体はこのリポジトリには入れていません。Debian のパッケージから取り、ビルド時に変換します。

## 用意するもの

Debian / Ubuntu では次のパッケージを入れます。

```
sudo apt install -y xfonts-shinonome pcf2bdf python3
```

- `xfonts-shinonome`：東雲フォント本体（PCF 形式）。`/usr/share/fonts/X11/misc/` に入ります
- `pcf2bdf`：PCF を BDF へ戻す道具。変換スクリプトが中で使います
- `python3`：変換スクリプトの実行に使います

使うファイルは3つです。

| ファイル | 中身 | 大きさ |
|---|---|---|
| `shnmk12.pcf.gz` | 全角（JIS X 0208） | 12×12 |
| `shnm6x12a.pcf.gz` | 半角の英字（ISO 8859-1） | 6×12 |
| `shnm6x12r.pcf.gz` | 半角カナ（JIS X 0201） | 6×12 |

## ビルド時の動き

通常のビルドでは、Meson が上のファイルを見つけると `tools/makefont.py` を実行して `SHGOTH12.UF5` を作り、フロッピーイメージに入れます。

ファイルが見つからない場合は、フォント無しでビルドが進み、Meson の実行時に警告が出ます。そのイメージでは文字が正しく描けません。

## 変換の中身

`tools/makefont.py` が行うことは次のとおりです。

1. PCF を `pcf2bdf` で BDF に戻し、字形のビットマップを読みます
2. 字の番号を UCS2 へ直します。全角は JIS X 0208 の番号から、半角カナは JIS X 0201 の番号から変換します
3. BayOS が読む UF5 形式で書き出します。形式は `system/sheet.cpp` の読み込み処理に合わせています（先頭2バイトが字形の数、その後に字形ごとの記録が続きます）

字形は元のドットのまま使います。切り抜いたり引き伸ばしたりはしません。

単体で実行すると、生成だけを確認できます。フォントの置き場所が違う場合は、第1引数でフォルダを指定します。BDF 形式のファイルがあるフォルダでも動きます。

```
python3 tools/makefont.py
```

## 確かめ方

```
meson setup build
ninja -C build
qemu-system-i386 -drive file=build/haribote.img,format=raw,if=floppy -boot order=a -m 32
```

起動画面でタイトルとプロンプトが読めること、コンソールで `hello` と打って出力が読めることを見ます。
