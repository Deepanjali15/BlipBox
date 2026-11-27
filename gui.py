"""BlipBox - Tkinter desktop app:  python gui.py"""
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, ttk

from PIL import ImageTk

import qr_core as qc


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BlipBox - QR Code Generator")
        self.resizable(False, False)
        self.img = None
        self.photo = None
        self.logo_path = None
        self.fg, self.bg = "#000000", "#ffffff"
        self.vars = {}
        self._build()

    # ---------------------------------------------------------------- layout
    def _build(self):
        left = ttk.Frame(self, padding=10)
        left.grid(row=0, column=0, sticky="n")
        right = ttk.Frame(self, padding=10)
        right.grid(row=0, column=1, sticky="n")

        self.tabs = ttk.Notebook(left)
        self.tabs.pack(fill="x")
        self._tab_text()
        self._tab_wifi()
        self._tab_email()
        self._tab_phone()
        self._tab_contact()

        opt = ttk.LabelFrame(left, text="Style & options", padding=8)
        opt.pack(fill="x", pady=8)
        self.fg_btn = tk.Button(opt, text="Foreground", bg=self.fg, fg="white",
                                command=lambda: self._pick("fg"))
        self.fg_btn.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
        self.bg_btn = tk.Button(opt, text="Background", bg=self.bg, fg="black",
                                command=lambda: self._pick("bg"))
        self.bg_btn.grid(row=0, column=1, padx=2, pady=2, sticky="ew")

        self.box = tk.IntVar(value=10)
        self.border = tk.IntVar(value=4)
        self.ec = tk.StringVar(value="M")
        ttk.Label(opt, text="Box size").grid(row=1, column=0, sticky="w")
        ttk.Spinbox(opt, from_=1, to=50, textvariable=self.box, width=6).grid(row=1, column=1, sticky="w")
        ttk.Label(opt, text="Border").grid(row=2, column=0, sticky="w")
        ttk.Spinbox(opt, from_=0, to=20, textvariable=self.border, width=6).grid(row=2, column=1, sticky="w")
        ttk.Label(opt, text="Error correction").grid(row=3, column=0, sticky="w")
        ttk.Combobox(opt, textvariable=self.ec, values=list(qc.ERROR_LEVELS), width=4,
                     state="readonly").grid(row=3, column=1, sticky="w")
        self.logo_lbl = ttk.Label(opt, text="No logo")
        self.logo_lbl.grid(row=4, column=0, sticky="w", pady=(6, 0))
        row = ttk.Frame(opt)
        row.grid(row=4, column=1, sticky="w", pady=(6, 0))
        ttk.Button(row, text="Logo…", command=self._pick_logo).pack(side="left")
        ttk.Button(row, text="✕", width=3, command=self._clear_logo).pack(side="left", padx=2)

        ttk.Button(left, text="Generate", command=self.generate).pack(fill="x")
        ttk.Button(left, text="Batch → ZIP…", command=self.batch).pack(fill="x", pady=(6, 0))

        self.preview = ttk.Label(right, text="Preview appears here", width=40, anchor="center")
        self.preview.pack(ipady=120)
        self.save_btn = ttk.Button(right, text="Save as PNG…", command=self.save, state="disabled")
        self.save_btn.pack(fill="x")
        self.status = ttk.Label(right, text="", foreground="gray")
        self.status.pack(pady=4)

    def _field(self, parent, label, key, row, show=None):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=2)
        v = tk.StringVar()
        ttk.Entry(parent, textvariable=v, width=32, show=show).grid(row=row, column=1, pady=2)
        self.vars[key] = v

    def _tab_text(self):
        f = ttk.Frame(self.tabs, padding=8)
        self.tabs.add(f, text="Text / URL")
        ttk.Label(f, text="Text or URL").pack(anchor="w")
        self.text = tk.Text(f, width=40, height=5)
        self.text.pack()

    def _tab_wifi(self):
        f = ttk.Frame(self.tabs, padding=8)
        self.tabs.add(f, text="Wi-Fi")
        self._field(f, "SSID", "w_ssid", 0)
        self._field(f, "Password", "w_pw", 1, show="•")
        self.w_sec = tk.StringVar(value="WPA")
        ttk.Label(f, text="Security").grid(row=2, column=0, sticky="w")
        ttk.Combobox(f, textvariable=self.w_sec, values=["WPA", "WEP", "nopass"],
                     state="readonly", width=10).grid(row=2, column=1, sticky="w")
        self.w_hidden = tk.BooleanVar()
        ttk.Checkbutton(f, text="Hidden network", variable=self.w_hidden).grid(row=3, column=1, sticky="w")

    def _tab_email(self):
        f = ttk.Frame(self.tabs, padding=8)
        self.tabs.add(f, text="Email")
        self._field(f, "To", "e_to", 0)
        self._field(f, "Subject", "e_sub", 1)
        self._field(f, "Body", "e_body", 2)

    def _tab_phone(self):
        f = ttk.Frame(self.tabs, padding=8)
        self.tabs.add(f, text="Phone")
        self._field(f, "Number", "p_num", 0)

    def _tab_contact(self):
        f = ttk.Frame(self.tabs, padding=8)
        self.tabs.add(f, text="Contact")
        for i, (lbl, key) in enumerate([("Name", "c_name"), ("Phone", "c_phone"), ("Email", "c_email"),
                                        ("Organization", "c_org"), ("Website", "c_url")]):
            self._field(f, lbl, key, i)

    # --------------------------------------------------------------- actions
    def _pick(self, which):
        c = colorchooser.askcolor(color=self.fg if which == "fg" else self.bg)[1]
        if not c:
            return
        if which == "fg":
            self.fg = c
            self.fg_btn.config(bg=c)
        else:
            self.bg = c
            self.bg_btn.config(bg=c)

    def _pick_logo(self):
        p = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.gif *.bmp")])
        if p:
            self.logo_path = p
            self.logo_lbl.config(text=p.split("/")[-1][:18])

    def _clear_logo(self):
        self.logo_path = None
        self.logo_lbl.config(text="No logo")

    def _payload(self):
        v = {k: x.get() for k, x in self.vars.items()}
        tab = self.tabs.index(self.tabs.select())
        if tab == 0:
            return qc.normalize_url(self.text.get("1.0", "end"))
        if tab == 1:
            return qc.wifi_payload(v["w_ssid"], v["w_pw"], self.w_sec.get(), self.w_hidden.get())
        if tab == 2:
            return qc.email_payload(v["e_to"], v["e_sub"], v["e_body"])
        if tab == 3:
            return qc.phone_payload(v["p_num"])
        return qc.vcard_payload(v["c_name"], v["c_phone"], v["c_email"], v["c_org"], v["c_url"])

    def _opts(self):
        try:
            return dict(fill_color=self.fg, back_color=self.bg, box_size=self.box.get(),
                        border=self.border.get(), error_correction=self.ec.get(), logo=self.logo_path)
        except tk.TclError:
            raise qc.QRInputError("Box size and border must be whole numbers.")

    def generate(self):
        try:
            self.img = qc.generate_qr(self._payload(), **self._opts())
        except qc.QRInputError as e:
            messagebox.showwarning("Cannot generate", str(e))
            return
        shown = self.img.copy()
        shown.thumbnail((320, 320))
        self.photo = ImageTk.PhotoImage(shown)
        self.preview.config(image=self.photo, text="")
        self.save_btn.config(state="normal")
        self.status.config(text=f"Generated {self.img.width}×{self.img.height}px")

    def save(self):
        if self.img is None:
            return
        p = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")],
                                         initialfile="qrcode.png")
        if p:
            try:
                qc.save_png(self.img, p)
                self.status.config(text=f"Saved {p}")
            except OSError as e:
                messagebox.showerror("Save failed", str(e))

    def batch(self):
        src = filedialog.askopenfilename(title="Text file (one entry per line)",
                                         filetypes=[("Text", "*.txt"), ("All", "*.*")])
        if not src:
            return
        try:
            with open(src, encoding="utf-8") as f:
                data, ok, errs = qc.batch_to_zip(f.read().splitlines(), **self._opts())
        except (qc.QRInputError, OSError, UnicodeDecodeError) as e:
            messagebox.showwarning("Batch failed", str(e))
            return
        dst = filedialog.asksaveasfilename(defaultextension=".zip", initialfile="qrcodes.zip",
                                           filetypes=[("ZIP", "*.zip")])
        if dst:
            with open(dst, "wb") as f:
                f.write(data)
            msg = f"Saved {ok} QR codes."
            if errs:
                msg += f"\n\nSkipped {len(errs)}:\n" + "\n".join(errs[:10])
            messagebox.showinfo("Batch complete", msg)


if __name__ == "__main__":
    App().mainloop()
