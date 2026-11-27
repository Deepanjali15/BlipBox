"""BlipBox core: QR-code logic: validation, payload builders, image generation, batch ZIP.
No GUI code here, so it is reusable from the CLI, Tkinter and Streamlit apps."""
import io
import re
import zipfile
from urllib.parse import quote

import qrcode
from qrcode.constants import ERROR_CORRECT_H, ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q
from qrcode.exceptions import DataOverflowError
from PIL import Image, ImageColor

ERROR_LEVELS = {
    "L": ERROR_CORRECT_L,  # ~7% recovery
    "M": ERROR_CORRECT_M,  # ~15%
    "Q": ERROR_CORRECT_Q,  # ~25%
    "H": ERROR_CORRECT_H,  # ~30%
}
MAX_CHARS = 2000


class QRInputError(ValueError):
    """Raised for empty, invalid or unsupported input."""


# ---------------------------------------------------------------- validation
def validate_text(text: str) -> str:
    if text is None or not str(text).strip():
        raise QRInputError("Input is empty. Please enter some text or a URL.")
    text = str(text).strip()
    if len(text) > MAX_CHARS:
        raise QRInputError(f"Input is too long ({len(text)} chars). Limit is {MAX_CHARS}.")
    if any(ord(c) < 32 and c not in "\n\r\t" for c in text):
        raise QRInputError("Input contains unsupported control characters.")
    return text


def validate_color(value: str, name: str = "color") -> str:
    try:
        ImageColor.getrgb(value)
    except (ValueError, AttributeError):
        raise QRInputError(f"Invalid {name}: {value!r}. Use a name (red) or hex (#ff0000).")
    return value


def normalize_url(text: str) -> str:
    """Add https:// to bare domains like 'example.com/page'."""
    text = validate_text(text)
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", text) or " " in text:
        return text
    if re.match(r"^(www\.)?[\w-]+(\.[\w-]+)+(/.*)?$", text):
        return "https://" + text
    return text


# ----------------------------------------------------------- payload builders
def _wifi_escape(s: str) -> str:
    return re.sub(r'([\\;,:"])', r"\\\1", s)


def wifi_payload(ssid: str, password: str = "", security: str = "WPA", hidden: bool = False) -> str:
    if not ssid.strip():
        raise QRInputError("Wi-Fi network name (SSID) is required.")
    security = security.upper()
    if security not in ("WPA", "WEP", "NOPASS"):
        raise QRInputError("Security must be WPA, WEP or nopass.")
    if security != "NOPASS" and not password:
        raise QRInputError("Password is required for secured networks.")
    out = f"WIFI:T:{security if security != 'NOPASS' else 'nopass'};S:{_wifi_escape(ssid)};"
    if security != "NOPASS":
        out += f"P:{_wifi_escape(password)};"
    if hidden:
        out += "H:true;"
    return out + ";"


def email_payload(to: str, subject: str = "", body: str = "") -> str:
    to = to.strip()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", to):
        raise QRInputError("Please enter a valid email address.")
    params = []
    if subject:
        params.append("subject=" + quote(subject))
    if body:
        params.append("body=" + quote(body))
    return f"mailto:{to}" + ("?" + "&".join(params) if params else "")


def phone_payload(number: str) -> str:
    cleaned = re.sub(r"[\s\-().]", "", number or "")
    if not re.match(r"^\+?\d{4,15}$", cleaned):
        raise QRInputError("Please enter a valid phone number (4-15 digits, optional +).")
    return f"tel:{cleaned}"


def vcard_payload(name: str, phone: str = "", email: str = "", org: str = "", url: str = "") -> str:
    if not name.strip():
        raise QRInputError("Contact name is required.")
    lines = ["BEGIN:VCARD", "VERSION:3.0", f"FN:{name.strip()}"]
    if org.strip():
        lines.append(f"ORG:{org.strip()}")
    if phone.strip():
        lines.append(f"TEL:{phone_payload(phone)[4:]}")
    if email.strip():
        lines.append(f"EMAIL:{email_payload(email)[7:]}")
    if url.strip():
        lines.append(f"URL:{url.strip()}")
    lines.append("END:VCARD")
    return "\n".join(lines)


# ------------------------------------------------------------- image creation
def generate_qr(
    data: str,
    fill_color: str = "black",
    back_color: str = "white",
    box_size: int = 10,
    border: int = 4,
    error_correction: str = "M",
    logo=None,
    logo_ratio: float = 0.22,
) -> Image.Image:
    """Return a PIL RGB image. `logo` may be a file path, file object or PIL image."""
    data = validate_text(data)
    validate_color(fill_color, "foreground color")
    validate_color(back_color, "background color")
    if fill_color.lower() == back_color.lower():
        raise QRInputError("Foreground and background colors must differ.")
    if not 1 <= box_size <= 50:
        raise QRInputError("Box size must be between 1 and 50.")
    if not 0 <= border <= 20:
        raise QRInputError("Border must be between 0 and 20.")
    level = error_correction.upper()
    if level not in ERROR_LEVELS:
        raise QRInputError("Error correction must be one of L, M, Q, H.")
    if logo is not None:
        level = "H"  # a logo covers modules, so use max error correction

    qr = qrcode.QRCode(version=None, error_correction=ERROR_LEVELS[level],
                       box_size=box_size, border=border)
    qr.add_data(data)
    try:
        qr.make(fit=True)
    except (DataOverflowError, ValueError):
        raise QRInputError("Data is too large to fit in a QR code.")
    img = qr.make_image(fill_color=fill_color, back_color=back_color).convert("RGB")

    if logo is not None:
        img = _add_logo(img, logo, back_color, logo_ratio)
    return img


def _add_logo(img: Image.Image, logo, back_color: str, ratio: float) -> Image.Image:
    try:
        logo_img = logo if isinstance(logo, Image.Image) else Image.open(logo)
        logo_img = logo_img.convert("RGBA")
    except Exception:
        raise QRInputError("Could not open the logo image.")
    ratio = min(max(ratio, 0.1), 0.3)
    side = int(img.width * ratio)
    logo_img.thumbnail((side, side), Image.LANCZOS)
    pad = max(2, side // 12)
    plate = Image.new("RGB", (logo_img.width + 2 * pad, logo_img.height + 2 * pad), back_color)
    plate.paste(logo_img, (pad, pad), logo_img)
    img.paste(plate, ((img.width - plate.width) // 2, (img.height - plate.height) // 2))
    return img


def save_png(img: Image.Image, path: str) -> str:
    if not path:
        raise QRInputError("No file path given.")
    if not path.lower().endswith(".png"):
        path += ".png"
    img.save(path, format="PNG")
    return path


def to_png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# ------------------------------------------------------------------- batch
def _slug(text: str, maxlen: int = 40) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    return (s or "qr")[:maxlen]


def batch_to_zip(lines, **options):
    """Make one QR per non-empty line. Returns (zip_bytes, ok_count, errors)."""
    items = [l.strip() for l in lines if l and l.strip()]
    if not items:
        raise QRInputError("Batch is empty. Provide at least one line of text.")
    buf = io.BytesIO()
    ok, errors = 0, []
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for i, item in enumerate(items, 1):
            try:
                img = generate_qr(item, **options)
            except QRInputError as e:
                errors.append(f"Line {i}: {e}")
                continue
            zf.writestr(f"{i:03d}_{_slug(item)}.png", to_png_bytes(img))
            ok += 1
    if ok == 0:
        raise QRInputError("No valid QR codes could be generated.\n" + "\n".join(errors))
    return buf.getvalue(), ok, errors
