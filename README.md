# QRコード作成システム

URLやテキストからQRコードを生成するデスクトップアプリです。

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 機能

- URL・テキストからQRコードを生成
- スタイル選択（四角 / 角丸 / 丸）
- 前景色・背景色をカスタマイズ
- ロゴ画像の埋め込み
- PNG / JPG / SVG 形式で保存
- バッチ生成CLI（複数のQRコードを一括生成）

## インストール

Python 3.8以上が必要です。

```bash
git clone https://github.com/masarion/qrcode_system.git
cd qrcode_system
pip install -r requirements.txt
```

## 使い方

### GUIアプリ

```bash
python qr_generator.py
```

Windowsの場合は `起動.bat` をダブルクリックでも起動できます。

### バッチ生成CLI

`input.txt` を作成し、各行に `ファイル名,テキスト` の形式で記述します。

```
google,https://google.com
github,https://github.com
```

```bash
python batch_qr.py input.txt --outdir output --format png
```

| オプション | 説明 | デフォルト |
|------------|------|-----------|
| `--outdir` | 出力フォルダ | `output` |
| `--size` | セルサイズ（px） | `10` |
| `--border` | 余白（マス数） | `4` |
| `--format` | 出力形式（png/jpg） | `png` |

## ライセンス

MIT License
