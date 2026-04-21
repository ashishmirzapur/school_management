import qrcode
from escpos.printer import Usb, Network, Win32Raw
from io import BytesIO

# ---------------- PRINTER SETUP ----------------
# 👉 METHOD 1: USB Printer (Recommended)
# apne printer ka VID/PID dalna padega
# p = Usb(0x04b8, 0x0202)

# 👉 METHOD 2: Network Printer
# p = Network("192.168.0.100")

# 👉 METHOD 3: Windows Default Printer (BEST)
p = Win32Raw()   # ye direct default printer pe print karega

# ---------------- QR CODE ----------------
def make_qr(data):
    qr = qrcode.make(data)
    buf = BytesIO()
    qr.save(buf, format="PNG")
    return buf.getvalue()

# ---------------- MAIN PRINT ----------------
def print_receipt(data, items):

    total = 0

    # HEADER
    p.set(align='center', bold=True, width=2, height=2)
    p.text("R.V.S. PUBLIC SCHOOL\n")

    p.set(align='center', bold=False, width=1, height=1)
    p.text("Prayagraj (U.P.)\n")
    p.text("------------------------------\n")

    # DETAILS
    p.set(align='left')
    p.text(f"Receipt No : {data.get('receipt_no')}\n")
    p.text(f"Date       : {data.get('receipt_date')}\n")
    p.text(f"Class      : {data.get('class_sec')}\n")
    p.text(f"Name       : {data.get('student_name')}\n")
    p.text(f"Father     : {data.get('father_name')}\n")

    p.text("------------------------------\n")

    # TABLE HEADER
    p.set(bold=True)
    p.text("Particular       Amount\n")
    p.set(bold=False)
    p.text("------------------------------\n")

    # ITEMS
    for it in items:
        name = (it.get("name") or it.get("particular") or "")[:15]
        amt = float(it.get("amt") or it.get("paid") or 0)

        total += amt

        p.text(f"{name:<15} {amt:>7.2f}\n")

    p.text("------------------------------\n")

    # TOTAL
    p.set(bold=True)
    p.text(f"TOTAL            {total:>7.2f}\n")
    p.set(bold=False)

    p.text("------------------------------\n")

    # QR
    qr_img = make_qr(f"{data.get('receipt_no')} ₹{total}")
    p.image(BytesIO(qr_img))

    p.text("\nThank You\n")

    # CUT
    p.cut()

    return total


# ---------------- TEST ----------------
if __name__ == "__main__":

    data = {
        "receipt_no": "3549",
        "receipt_date": "30-10-2025",
        "class_sec": "IX B",
        "student_name": "KARTIK",
        "father_name": "NARENDRA"
    }

    items = [
        {"name": "Composite Fees", "amt": 2400}
    ]

    print_receipt(data, items)