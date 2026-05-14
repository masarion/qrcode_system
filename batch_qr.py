"""
バッチQRコード生成CLI
使い方: python batch_qr.py input.txt [--outdir output] [--size 10] [--format png]

input.txt の形式:
  各行に「ファイル名,テキスト」または「テキスト」（ファイル名は自動生成）
"""
import argparse
import os
import sys
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers.pil import SquareModuleDrawer


def generate_qr(text: str, output_path: str, box_size: int = 10, border: int = 4, fmt: str = "png"):
    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=box_size,
        border=border,
    )
    qr.add_data(text)
    qr.make(fit=True)
    img = qr.make_image(image_factory=StyledPilImage, module_drawer=SquareModuleDrawer())._img
    img = img.convert("RGB")
    img.save(output_path, fmt.upper() if fmt != "jpg" else "JPEG")
    print(f"  [OK] {output_path}")


def main():
    parser = argparse.ArgumentParser(description="バッチQRコード生成ツール")
    parser.add_argument("input", help="入力テキストファイル（各行: ファイル名,テキスト または テキスト）")
    parser.add_argument("--outdir", default="output", help="出力フォルダ（デフォルト: output）")
    parser.add_argument("--size", type=int, default=10, help="セルサイズ px（デフォルト: 10）")
    parser.add_argument("--border", type=int, default=4, help="余白マス数（デフォルト: 4）")
    parser.add_argument("--format", default="png", choices=["png", "jpg"], help="出力形式")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"エラー: ファイルが見つかりません: {args.input}", file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.outdir, exist_ok=True)

    with open(args.input, encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip() and not l.startswith("#")]

    print(f"{len(lines)} 件のQRコードを生成します...")
    for i, line in enumerate(lines, 1):
        if "," in line:
            name, text = line.split(",", 1)
            name = name.strip()
            text = text.strip()
        else:
            name = f"qr_{i:04d}"
            text = line

        filename = f"{name}.{args.format}"
        output_path = os.path.join(args.outdir, filename)
        generate_qr(text, output_path, box_size=args.size, border=args.border, fmt=args.format)

    print(f"\n完了: {len(lines)} 件を '{args.outdir}' に保存しました。")


if __name__ == "__main__":
    main()
