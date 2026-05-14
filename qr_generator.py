import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
import qrcode
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers.pil import RoundedModuleDrawer, CircleModuleDrawer, SquareModuleDrawer
from PIL import Image, ImageTk
import os
import datetime


class QRCodeGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("QRコード作成システム")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        self.root.configure(bg="#f0f4f8")

        self.qr_image = None
        self.preview_image = None
        self.fg_color = "#000000"
        self.bg_color = "#FFFFFF"

        self._build_ui()

    def _build_ui(self):
        # タイトルバー
        title_frame = tk.Frame(self.root, bg="#2563eb", pady=12)
        title_frame.pack(fill="x")
        tk.Label(
            title_frame,
            text="QRコード作成システム",
            font=("Yu Gothic UI", 16, "bold"),
            fg="white",
            bg="#2563eb",
        ).pack()

        # メインコンテナ
        main = tk.Frame(self.root, bg="#f0f4f8")
        main.pack(fill="both", expand=True, padx=20, pady=15)

        # 左パネル（設定）
        left = tk.LabelFrame(
            main,
            text="  設定  ",
            font=("Yu Gothic UI", 11, "bold"),
            bg="#f0f4f8",
            fg="#1e40af",
            padx=15,
            pady=10,
        )
        left.pack(side="left", fill="y", padx=(0, 10))

        # テキスト入力
        tk.Label(left, text="URL / テキスト", font=("Yu Gothic UI", 10), bg="#f0f4f8", anchor="w").pack(fill="x", pady=(0, 3))
        self.text_var = tk.StringVar(value="https://example.com")
        text_entry = tk.Entry(left, textvariable=self.text_var, font=("Yu Gothic UI", 10), width=32, relief="solid", bd=1)
        text_entry.pack(fill="x", pady=(0, 12))

        # エラー訂正レベル
        tk.Label(left, text="エラー訂正レベル", font=("Yu Gothic UI", 10), bg="#f0f4f8", anchor="w").pack(fill="x", pady=(0, 3))
        self.error_var = tk.StringVar(value="M")
        ec_frame = tk.Frame(left, bg="#f0f4f8")
        ec_frame.pack(fill="x", pady=(0, 12))
        for level, desc in [("L", "低 7%"), ("M", "中 15%"), ("Q", "高 25%"), ("H", "最高 30%")]:
            tk.Radiobutton(
                ec_frame,
                text=f"{level}（{desc}）",
                variable=self.error_var,
                value=level,
                font=("Yu Gothic UI", 9),
                bg="#f0f4f8",
                activebackground="#f0f4f8",
            ).pack(anchor="w")

        # ボックスサイズ
        tk.Label(left, text="セルサイズ（px）", font=("Yu Gothic UI", 10), bg="#f0f4f8", anchor="w").pack(fill="x", pady=(0, 3))
        self.box_size = tk.IntVar(value=10)
        size_frame = tk.Frame(left, bg="#f0f4f8")
        size_frame.pack(fill="x", pady=(0, 12))
        tk.Scale(size_frame, from_=5, to=20, orient="horizontal", variable=self.box_size,
                 bg="#f0f4f8", length=200, showvalue=True, font=("Yu Gothic UI", 9)).pack(fill="x")

        # ボーダー
        tk.Label(left, text="余白（マス数）", font=("Yu Gothic UI", 10), bg="#f0f4f8", anchor="w").pack(fill="x", pady=(0, 3))
        self.border = tk.IntVar(value=4)
        tk.Scale(left, from_=1, to=10, orient="horizontal", variable=self.border,
                 bg="#f0f4f8", length=200, showvalue=True, font=("Yu Gothic UI", 9)).pack(fill="x", pady=(0, 12))

        # スタイル
        tk.Label(left, text="モジュールスタイル", font=("Yu Gothic UI", 10), bg="#f0f4f8", anchor="w").pack(fill="x", pady=(0, 3))
        self.style_var = tk.StringVar(value="square")
        style_frame = tk.Frame(left, bg="#f0f4f8")
        style_frame.pack(fill="x", pady=(0, 12))
        for val, label in [("square", "四角"), ("rounded", "角丸"), ("circle", "丸")]:
            tk.Radiobutton(style_frame, text=label, variable=self.style_var, value=val,
                           font=("Yu Gothic UI", 9), bg="#f0f4f8", activebackground="#f0f4f8").pack(side="left", padx=4)

        # 色設定
        tk.Label(left, text="色設定", font=("Yu Gothic UI", 10), bg="#f0f4f8", anchor="w").pack(fill="x", pady=(0, 5))
        color_frame = tk.Frame(left, bg="#f0f4f8")
        color_frame.pack(fill="x", pady=(0, 15))

        self.fg_btn = tk.Button(color_frame, text="前景色", command=self._pick_fg,
                                font=("Yu Gothic UI", 9), bg="#000000", fg="white",
                                relief="solid", bd=1, padx=10, pady=4, cursor="hand2")
        self.fg_btn.pack(side="left", padx=(0, 8))

        self.bg_btn = tk.Button(color_frame, text="背景色", command=self._pick_bg,
                                font=("Yu Gothic UI", 9), bg="#ffffff", fg="black",
                                relief="solid", bd=1, padx=10, pady=4, cursor="hand2")
        self.bg_btn.pack(side="left")

        # ロゴ埋め込み
        tk.Label(left, text="ロゴ画像（任意）", font=("Yu Gothic UI", 10), bg="#f0f4f8", anchor="w").pack(fill="x", pady=(0, 3))
        logo_frame = tk.Frame(left, bg="#f0f4f8")
        logo_frame.pack(fill="x", pady=(0, 15))
        self.logo_path = tk.StringVar(value="")
        self.logo_label = tk.Label(logo_frame, textvariable=self.logo_path, font=("Yu Gothic UI", 8),
                                   bg="#f0f4f8", fg="#6b7280", width=22, anchor="w", wraplength=160)
        self.logo_label.pack(side="left")
        tk.Button(logo_frame, text="選択", command=self._pick_logo,
                  font=("Yu Gothic UI", 9), relief="solid", bd=1, padx=6, cursor="hand2").pack(side="left", padx=4)
        tk.Button(logo_frame, text="✕", command=lambda: self.logo_path.set(""),
                  font=("Yu Gothic UI", 9), relief="solid", bd=1, padx=4, cursor="hand2").pack(side="left")

        # 生成ボタン
        tk.Button(
            left,
            text="　QRコードを生成　",
            command=self._generate,
            font=("Yu Gothic UI", 11, "bold"),
            bg="#2563eb",
            fg="white",
            relief="flat",
            padx=10,
            pady=8,
            cursor="hand2",
            activebackground="#1d4ed8",
            activeforeground="white",
        ).pack(fill="x", pady=(0, 8))

        # 右パネル（プレビュー & 保存）
        right = tk.Frame(main, bg="#f0f4f8")
        right.pack(side="left", fill="both", expand=True)

        preview_frame = tk.LabelFrame(
            right,
            text="  プレビュー  ",
            font=("Yu Gothic UI", 11, "bold"),
            bg="#f0f4f8",
            fg="#1e40af",
            padx=10,
            pady=10,
        )
        preview_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.canvas = tk.Canvas(preview_frame, bg="white", relief="solid", bd=1, width=400, height=400)
        self.canvas.pack(expand=True)
        self.canvas.create_text(200, 200, text="ここにプレビューが表示されます",
                                fill="#9ca3af", font=("Yu Gothic UI", 11))

        # 保存パネル
        save_frame = tk.LabelFrame(
            right,
            text="  保存  ",
            font=("Yu Gothic UI", 11, "bold"),
            bg="#f0f4f8",
            fg="#1e40af",
            padx=10,
            pady=8,
        )
        save_frame.pack(fill="x")

        fmt_row = tk.Frame(save_frame, bg="#f0f4f8")
        fmt_row.pack(fill="x", pady=(0, 8))
        tk.Label(fmt_row, text="形式:", font=("Yu Gothic UI", 10), bg="#f0f4f8").pack(side="left")
        self.fmt_var = tk.StringVar(value="PNG")
        for fmt in ["PNG", "JPG", "SVG"]:
            tk.Radiobutton(fmt_row, text=fmt, variable=self.fmt_var, value=fmt,
                           font=("Yu Gothic UI", 10), bg="#f0f4f8", activebackground="#f0f4f8").pack(side="left", padx=6)

        btn_row = tk.Frame(save_frame, bg="#f0f4f8")
        btn_row.pack(fill="x")
        tk.Button(btn_row, text="名前を付けて保存", command=self._save_as,
                  font=("Yu Gothic UI", 10), bg="#059669", fg="white", relief="flat",
                  padx=10, pady=6, cursor="hand2", activebackground="#047857", activeforeground="white").pack(side="left", padx=(0, 8))
        tk.Button(btn_row, text="デスクトップに保存", command=self._save_desktop,
                  font=("Yu Gothic UI", 10), bg="#7c3aed", fg="white", relief="flat",
                  padx=10, pady=6, cursor="hand2", activebackground="#6d28d9", activeforeground="white").pack(side="left")

        # ステータスバー
        self.status_var = tk.StringVar(value="準備完了")
        status_bar = tk.Label(self.root, textvariable=self.status_var, font=("Yu Gothic UI", 9),
                              bg="#e2e8f0", fg="#475569", anchor="w", padx=10, pady=4, relief="sunken")
        status_bar.pack(fill="x", side="bottom")

    def _pick_fg(self):
        color = colorchooser.askcolor(color=self.fg_color, title="前景色を選択")[1]
        if color:
            self.fg_color = color
            self.fg_btn.configure(bg=color, fg="white" if self._is_dark(color) else "black")

    def _pick_bg(self):
        color = colorchooser.askcolor(color=self.bg_color, title="背景色を選択")[1]
        if color:
            self.bg_color = color
            self.bg_btn.configure(bg=color, fg="white" if self._is_dark(color) else "black")

    def _is_dark(self, hex_color):
        hex_color = hex_color.lstrip("#")
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        return (r * 299 + g * 587 + b * 114) / 1000 < 128

    def _pick_logo(self):
        path = filedialog.askopenfilename(
            title="ロゴ画像を選択",
            filetypes=[("画像ファイル", "*.png *.jpg *.jpeg *.gif *.bmp"), ("すべて", "*.*")],
        )
        if path:
            self.logo_path.set(os.path.basename(path))
            self._logo_full_path = path

    def _generate(self):
        text = self.text_var.get().strip()
        if not text:
            messagebox.showwarning("入力エラー", "URLまたはテキストを入力してください。")
            return

        try:
            ec_map = {"L": qrcode.constants.ERROR_CORRECT_L,
                      "M": qrcode.constants.ERROR_CORRECT_M,
                      "Q": qrcode.constants.ERROR_CORRECT_Q,
                      "H": qrcode.constants.ERROR_CORRECT_H}

            style = self.style_var.get()
            drawer_map = {
                "square": SquareModuleDrawer(),
                "rounded": RoundedModuleDrawer(),
                "circle": CircleModuleDrawer(),
            }

            qr = qrcode.QRCode(
                error_correction=ec_map[self.error_var.get()],
                box_size=self.box_size.get(),
                border=self.border.get(),
            )
            qr.add_data(text)
            qr.make(fit=True)

            img = qr.make_image(
                image_factory=StyledPilImage,
                module_drawer=drawer_map[style],
            )._img

            # 色適用
            fg = tuple(int(self.fg_color.lstrip("#")[i:i+2], 16) for i in (0, 2, 4))
            bg = tuple(int(self.bg_color.lstrip("#")[i:i+2], 16) for i in (0, 2, 4))
            img = img.convert("RGBA")
            data = img.load()
            w, h = img.size
            for y in range(h):
                for x in range(w):
                    r, g, b, a = data[x, y]
                    if r < 128:
                        data[x, y] = (*fg, 255)
                    else:
                        data[x, y] = (*bg, 255)
            img = img.convert("RGB")

            # ロゴ埋め込み
            logo_path = getattr(self, "_logo_full_path", "")
            if self.logo_path.get() and logo_path and os.path.exists(logo_path):
                logo = Image.open(logo_path).convert("RGBA")
                max_logo = min(img.size) // 4
                logo.thumbnail((max_logo, max_logo))
                pos = ((img.size[0] - logo.size[0]) // 2, (img.size[1] - logo.size[1]) // 2)
                img.paste(logo, pos, logo)

            self.qr_image = img

            # プレビュー更新
            preview = img.copy()
            canvas_w = self.canvas.winfo_width() or 400
            canvas_h = self.canvas.winfo_height() or 400
            max_dim = min(canvas_w - 20, canvas_h - 20, 380)
            preview.thumbnail((max_dim, max_dim))
            self.preview_image = ImageTk.PhotoImage(preview)
            self.canvas.delete("all")
            cx, cy = (canvas_w) // 2, (canvas_h) // 2
            self.canvas.create_image(cx, cy, anchor="center", image=self.preview_image)

            self.status_var.set(f"生成完了 — サイズ: {img.size[0]}×{img.size[1]}px  |  {datetime.datetime.now().strftime('%H:%M:%S')}")

        except Exception as e:
            messagebox.showerror("エラー", f"QRコードの生成に失敗しました:\n{e}")

    def _save_as(self):
        if not self.qr_image:
            messagebox.showwarning("未生成", "先にQRコードを生成してください。")
            return
        fmt = self.fmt_var.get()
        ext = fmt.lower()
        path = filedialog.asksaveasfilename(
            defaultextension=f".{ext}",
            filetypes=[(f"{fmt}ファイル", f"*.{ext}"), ("すべて", "*.*")],
            initialfile=f"qrcode_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}",
        )
        if path:
            self._save_image(path, fmt)

    def _save_desktop(self):
        if not self.qr_image:
            messagebox.showwarning("未生成", "先にQRコードを生成してください。")
            return
        fmt = self.fmt_var.get()
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        filename = f"qrcode_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.{fmt.lower()}"
        path = os.path.join(desktop, filename)
        self._save_image(path, fmt)
        messagebox.showinfo("保存完了", f"デスクトップに保存しました:\n{filename}")

    def _save_image(self, path, fmt):
        try:
            if fmt == "SVG":
                qr = qrcode.QRCode(
                    error_correction={"L": qrcode.constants.ERROR_CORRECT_L,
                                      "M": qrcode.constants.ERROR_CORRECT_M,
                                      "Q": qrcode.constants.ERROR_CORRECT_Q,
                                      "H": qrcode.constants.ERROR_CORRECT_H}[self.error_var.get()],
                    box_size=self.box_size.get(),
                    border=self.border.get(),
                )
                qr.add_data(self.text_var.get().strip())
                qr.make(fit=True)
                import qrcode.image.svg as svg_factory
                img = qr.make_image(image_factory=svg_factory.SvgImage)
                with open(path, "wb") as f:
                    img.save(f)
            else:
                save_img = self.qr_image.copy()
                if fmt == "JPG":
                    save_img = save_img.convert("RGB")
                    save_img.save(path, "JPEG", quality=95)
                else:
                    save_img.save(path, "PNG")
            self.status_var.set(f"保存完了: {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("保存エラー", f"保存に失敗しました:\n{e}")


def main():
    root = tk.Tk()
    app = QRCodeGenerator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
