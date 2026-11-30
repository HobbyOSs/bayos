# フォント（SHGOTH12.UF5）について

BayOS は起動時にフロッピーから `SHGOTH12.UF5` を読み、文字を描くときに使います。このファイルが無いと、文字が正しく描けません。

フォントは東雲ゴシック12（/efont Project）です。12ドットで作られたフォントなので、輪郭フォントを12ドットへ縮めたものより読みやすくなります。東雲フォントは Public Domain で配られており、改造、他の形式への変換、組み込み、再配布ができます。

## 通常のビルド

フォントの元データ（BDF 形式）は `tools/fonts/` に入っています。通常のビルドでは、Meson が `tools/makefont.py` を実行して `SHGOTH12.UF5` を作り、フロッピーイメージに入れます。手作業は要りません。ビルドには python3 が必要です。

| ファイル | 中身 | 大きさ |
|---|---|---|
| `tools/fonts/shnmk12.bdf` | 全角（JIS X 0208） | 12×12 |
| `tools/fonts/shnm6x12a.bdf` | 半角の英字（ISO 8859-1） | 6×12 |
| `tools/fonts/shnm6x12r.bdf` | 半角カナ（JIS X 0201） | 6×12 |

## 変換の中身

`tools/makefont.py` が行うことは次のとおりです。

1. BDF から字形のビットマップを読みます
2. 字の番号を UCS2 へ直します。全角は JIS X 0208 の番号から、半角カナは JIS X 0201 の番号から変換します
3. BayOS が読む UF5 形式で書き出します。形式は `system/sheet.cpp` の読み込み処理に合わせています（先頭2バイトが字形の数、その後に字形ごとの記録が続きます）

字形は元のドットのまま使います。切り抜いたり引き伸ばしたりはしません。

単体で実行すると、生成だけを確認できます。

```
python3 tools/makefont.py tools/fonts /tmp/SHGOTH12.UF5
```

## フォントの元データを入れ直す場合

東雲フォントの配布物から BDF を取り直す手順です。Debian / Ubuntu で行います。

```
sudo apt install -y xfonts-shinonome pcf2bdf
for f in shnmk12 shnm6x12a shnm6x12r; do
    zcat /usr/share/fonts/X11/misc/$f.pcf.gz > /tmp/$f.pcf
    pcf2bdf /tmp/$f.pcf > tools/fonts/$f.bdf
done
```

- `xfonts-shinonome`：東雲フォント本体（PCF 形式）。`/usr/share/fonts/X11/misc/` に入ります
- `pcf2bdf`：PCF を BDF へ戻す道具です

入れ直した後は、通常のビルドで確かめます。

## 確かめ方

```
meson setup build
ninja -C build
qemu-system-i386 -drive file=build/haribote.img,format=raw,if=floppy -boot order=a -m 32
```

起動画面でタイトルとプロンプトが読めること、コンソールで `hello` と打って出力が読めることを見ます。
