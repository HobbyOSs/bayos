# bayos

ハリボテOS系のOSを C++ で書き直したものです。

## ビルド

rakusk（ELF 出力対応版）、Meson、Ninja、32ビット対応の g++、binutils、python3 が必要です。mtools があるとフロッピーイメージも作ります。

```
meson setup build
ninja -C build
```

`ipl.bin`、`asmhead.bin`、`haribote.sys`（asmhead.bin とカーネル本体をつないだもの）、アプリ5本（hello、cat、bball、guitest、noiz2bg の .hrb）、`haribote.img` ができます。

フォントファイル（SHGOTH12.UF5）は、ビルド時に東雲フォントのパッケージから作ってイメージに入れます。詳しくは `tools/FONT.md` を見てください。壁紙の BAYOS.BM5 はこのリポジトリに無いため、イメージには入りません。
