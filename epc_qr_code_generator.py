import qrcode
from PIL import Image, ImageDraw, ImageFont

_IBAN_LENGTHS = {
    "AL": 28,
    "AD": 24,
    "AT": 20,
    "AZ": 28,
    "BH": 22,
    "BE": 16,
    "BA": 20,
    "BR": 29,
    "BG": 22,
    "CR": 22,
    "HR": 21,
    "CY": 28,
    "CZ": 24,
    "DK": 18,
    "DO": 28,
    "EE": 20,
    "FO": 18,
    "FI": 18,
    "FR": 27,
    "GE": 22,
    "DE": 22,
    "GI": 23,
    "GR": 27,
    "GL": 18,
    "GT": 28,
    "HU": 28,
    "IS": 26,
    "IE": 22,
    "IL": 23,
    "IT": 27,
    "JO": 30,
    "KZ": 20,
    "KW": 30,
    "LV": 21,
    "LB": 28,
    "LI": 21,
    "LT": 20,
    "LU": 20,
    "MK": 19,
    "MT": 31,
    "MR": 27,
    "MU": 30,
    "MC": 27,
    "MD": 24,
    "ME": 22,
    "NL": 18,
    "NO": 15,
    "PK": 24,
    "PS": 29,
    "PL": 28,
    "PT": 25,
    "QA": 29,
    "RO": 24,
    "SM": 27,
    "SA": 24,
    "RS": 22,
    "SK": 24,
    "SI": 19,
    "ES": 24,
    "SE": 24,
    "CH": 21,
    "TN": 24,
    "TR": 26,
    "AE": 23,
    "GB": 22,
    "VG": 24,
}


def _char_to_number(ch: str) -> str:
    if ch.isdigit():
        return ch
    return str(ord(ch) - 55)


def validate_iban(iban: str, check_country: bool = True) -> bool:
    if not isinstance(iban, str):
        return False

    s = iban.replace(" ", "").replace("\t", "").upper()

    if len(s) < 5:
        return False
    if not (s[:2].isalpha() and s[2:4].isdigit()):
        return False
    if not all(ch.isalnum() for ch in s):
        return False

    country = s[:2]
    if check_country:
        expected = _IBAN_LENGTHS.get(country)
        if expected is not None and len(s) != expected:
            return False
        if expected is None and not (15 <= len(s) <= 34):
            return False
    else:
        if not (15 <= len(s) <= 34):
            return False

    rearranged = s[4:] + s[:4]

    remainder = 0
    for ch in rearranged:
        numstr = _char_to_number(ch)
        for digit_char in numstr:
            remainder = (remainder * 10 + (ord(digit_char) - 48)) % 97

    return remainder == 1


def _text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont):
    try:
        bbox = draw.textbbox((0, 0), text, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        return w, h
    except Exception:
        pass

    try:
        return draw.textsize(text, font=font)
    except Exception:
        pass

    try:
        return font.getsize(text)
    except Exception:
        return (len(text) * 6, 11)


def build_epc_payload(iban: str, bic: str, name: str, amount: float, remittance: str):
    amount_str = f"EUR{amount:.2f}" if amount is not None else ""
    lines = ["BCD", "002", "1", "SCT", bic, name, iban, amount_str, "", "", remittance]
    payload = "\n".join(lines)
    return payload


def generate_epc_qr_with_frame(
    iban: str,
    bic: str,
    name: str,
    amount: float,
    remittance_info: str,
    output_file: str,
    frame_text: str,
    frame_height: int = 64,
    frame_color=(0, 0, 0),
    text_color=(255, 255, 255),
    qr_box_size: int = 10,
    qr_border: int = 4,
):
    payload = build_epc_payload(iban, bic, name, amount, remittance_info)

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=qr_box_size,
        border=qr_border,
    )
    qr.add_data(payload)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

    new_w = qr_img.width
    new_h = qr_img.height + (frame_height if frame_text else 0)
    final = Image.new("RGB", (new_w, new_h), "white")
    final.paste(qr_img, (0, 0))

    if frame_text:
        draw = ImageDraw.Draw(final)
        draw.rectangle([0, qr_img.height, new_w, new_h], fill=frame_color)
        font_size = int(frame_height * 0.5)
        font = ImageFont.load_default(font_size)
        text_w, text_h = _text_size(draw, frame_text, font)
        while text_w > (new_w - 10) and font_size > 8:
            font_size -= 2
            font = ImageFont.load_default(font_size)
            text_w, text_h = _text_size(draw, frame_text, font)

        text_x = (new_w - text_w) // 2
        text_y = qr_img.height + (frame_height - text_h) // 2

        draw.text((text_x, text_y), frame_text, fill=text_color, font=font)

    final.save(output_file)
    print(f"Saved: {output_file}")


if __name__ == "__main__":
    while not validate_iban((iban := input("Enter IBAN: "))):
        print("Invalid IBAN, please try again.")
    bic = input("Enter BIC (or leave empty): ") or ""
    name = input("Enter Recipient Name: ")
    while not (amount_str := input("Enter Amount (e.g., 123.45): ")).replace('.', '', 1).isdigit():
        print("Invalid amount, please enter a numeric value.")
    amount = float(amount_str)
    remittance_info = input("Enter Remittance Info (e.g., Invoice number): ")
    frame_text = input("Enter Frame Text (Optional): ")
    output_file = input("Enter output file name (e.g., epc_qr.png): ") or "epc_qr.png"
    if not output_file.lower().endswith((".png", ".jpg", ".jpeg")):
        output_file += ".png"
    generate_epc_qr_with_frame(
        iban=iban,
        bic=bic,
        name=name,
        amount=amount,
        remittance_info=remittance_info,
        output_file=output_file,
        frame_text=frame_text,
    )
