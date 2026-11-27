"""BlipBox command-line interface.
Examples:
  python cli.py "https://example.com" -o site.png
  python cli.py "hello" --fg "#1a73e8" --bg white --logo logo.png
  python cli.py --batch links.txt --zip codes.zip
"""
import argparse
import sys

import qr_core as qc


def main():
    p = argparse.ArgumentParser(prog="blipbox", description="BlipBox - QR code generator")
    p.add_argument("text", nargs="?", help="Text or URL to encode")
    p.add_argument("-o", "--output", default="qrcode.png")
    p.add_argument("--fg", default="black", help="Foreground color")
    p.add_argument("--bg", default="white", help="Background color")
    p.add_argument("--box-size", type=int, default=10)
    p.add_argument("--border", type=int, default=4)
    p.add_argument("--ec", default="M", choices=list("LMQH"), help="Error correction")
    p.add_argument("--logo", help="Path to center logo image")
    p.add_argument("--batch", help="Text file with one entry per line")
    p.add_argument("--zip", default="qrcodes.zip", help="ZIP output for --batch")
    p.add_argument("--wifi", nargs="+", metavar=("SSID", "PASSWORD"), help="Wi-Fi QR: SSID [PASSWORD]")
    a = p.parse_args()

    opts = dict(fill_color=a.fg, back_color=a.bg, box_size=a.box_size,
                border=a.border, error_correction=a.ec, logo=a.logo)
    try:
        if a.batch:
            with open(a.batch, encoding="utf-8") as f:
                data, ok, errs = qc.batch_to_zip(f.read().splitlines(), **opts)
            with open(a.zip, "wb") as f:
                f.write(data)
            print(f"Saved {ok} QR codes to {a.zip}")
            for e in errs:
                print("Skipped:", e, file=sys.stderr)
            return
        if a.wifi:
            text = qc.wifi_payload(a.wifi[0], a.wifi[1] if len(a.wifi) > 1 else "",
                                   "WPA" if len(a.wifi) > 1 else "nopass")
        else:
            text = qc.normalize_url(a.text)
        path = qc.save_png(qc.generate_qr(text, **opts), a.output)
        print("Saved", path)
    except (qc.QRInputError, OSError) as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
