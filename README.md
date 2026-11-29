# bayos

ハリボテOS系のOSを C++ で書き直したものです。

## ビルド

rakusk（ELF 出力対応版）、Meson、Ninja、32ビット対応の g++、binutils が必要です。

```
meson setup build
ninja -C build
```

`ipl.bin`、`asmhead.bin`、`haribote.sys`（asmhead.bin とカーネル本体をつないだもの）ができます。

## 未対応

- カーネル本体に bim / hrb 形式のヘッダが無いため、まだ起動しません
- アプリ側（apilib、baygui、apps）とフロッピーイメージの組み立て
