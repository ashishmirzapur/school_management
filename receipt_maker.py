import os
import webbrowser
import datetime
import base64
from io import BytesIO
import qrcode
import pdfkit
import urllib.parse
import sys 
import subprocess

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS   # EXE mode
    except:
        base_path = os.path.abspath(".")  # normal mode
    return os.path.join(base_path, relative_path)
# 🔥 OPTIONAL THERMAL IMPORT
try:
    from thermal_print import print_receipt
    THERMAL_AVAILABLE = True
except:
    THERMAL_AVAILABLE = False
import sys

def get_base_path():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))
# ---------------- CONFIG ----------------
BASE_DIR = get_base_path()

date_folder = datetime.datetime.now().strftime("%Y-%m-%d")

html_dir = os.path.join(BASE_DIR, "receipts", date_folder)
pdf_dir = os.path.join(BASE_DIR, "receipts_out", date_folder)

os.makedirs(html_dir, exist_ok=True)
os.makedirs(pdf_dir, exist_ok=True)

LOGO_PATH = "logo.png"
WKHTML_PATH = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"



if os.path.exists(WKHTML_PATH):
    config = pdfkit.configuration(wkhtmltopdf=WKHTML_PATH)
else:
    config = None
    print("wkhtmltopdf not found, PDF disabled")



# ---------------- TEMPLATE ----------------
def load_template():
    return """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>

@page{
    size: 80mm 300mm;
    margin: 0;
}

body{
    width:80mm;
    margin:auto;
    font-family: Arial;
    font-size:11px;
}

.header{
    text-align:center;
}

.logo{
    width:65px;
    margin-bottom:5px;
}

.title{
    font-size:15px;
    font-weight:bold;
}

.subtitle{
    font-size:11px;
}

.address{
    font-size:10px;
    margin-top:2px;
}

hr{
    border:1px solid #000;
    margin:6px 0;
}

.info{
    width:100%;
    margin-top:5px;
}

.info td{
    padding:2px 0;
    vertical-align:top;
}

.table{
    width:100%;
    border-collapse:collapse;
    margin-top:5px;
}

.table th, .table td{
    border:1px solid #000;
    padding:4px 2px;
    font-size:10px;
}

.table th{
    text-align:center;
}

.right{
    text-align:right;
}

.center{
    text-align:center;
}

.total-row td{
    font-weight:bold;
}

.qr{
    text-align:center;
    margin-top:8px;
}

.qr img{
    width:65px;
}

.footer{
    margin-top:10px;
    font-size:10px;
}

.signature{
    margin-top:15px;
}

</style>
</head>

<body>

<div class="header">
    <img src="{{logo_src}}" class="logo">
    <div class="title">R.V.S. PUBLIC SCHOOL</div>
    <div class="subtitle">(Co-ed. School, Affiliated to UP Board)</div>
    <div class="address">
        Azadnagar, Jalalabad, Shahjahanpur (U.P.)<br>
        Phone: 9026434888, 9451105777
    </div>
</div>

<hr>

<div class="center"><b>Fees Receipt</b></div>

<table class="info">
<tr>
<td><b>Receipt No:</b> {{receipt_no}}</td>
<td class="right"><b>Date:</b> {{receipt_date}}</td>
</tr>

<tr>
<td><b>Admission No:</b><br>{{admission_no}}</td>
<td class="right"><b>Class:</b> {{class_sec}}</td>
</tr>

<tr>
<td><b>Name:</b> {{student_name}}</td>
<td class="right">
    <img src="{{qr_src}}" style="width:60px;">
</td>
</tr>

<tr>
<td><b>Father:</b> {{father_name}}</td>
<td></td>
</tr>

<tr>
<td><b>Inst Bank:</b> {{narration}}</td>
<td></td>
</tr>

</table>

<table class="table">
<tr>
<th>Particular</th>
<th>Fees</th>
<th>Paid</th>
</tr>

{{fee_rows}}

<tr class="total-row">
    <td colspan="2" style="text-align:right; font-weight:bold;">
        Total
    </td>
    <td style="text-align:right; font-weight:bold;">
        ₹ {{total_amount}}
    </td>
</tr>

</table>

<br>

<b>Amount in words:</b> {{amount_words}} Only

<br><br>

<b>Narration:</b> {{narration}}

<div class="signature">
<br><br>
_________________________<br>
Accountant
</div>
<div style="text-align:center; margin-top:15px; font-size:10px;">
This is a computer-generated receipt.<br>
No signature required.
</div>
</body>
</html>
"""


# ---------------- LOGO ----------------
def get_logo():
    try:
        logo_file = resource_path("src/logo.png")

        if os.path.exists(logo_file):
            with open(logo_file, "rb") as f:
                return "data:image/png;base64," + base64.b64encode(f.read()).decode()

        print("Logo not found:", logo_file)
        return ""

    except Exception as e:
        print("Logo error:", e)
        return ""
   

# ---------------- QR ----------------
def make_qr(text):
    try:
        qr = qrcode.make(text)
        buf = BytesIO()
        qr.save(buf, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    except:
        return ""

# ---------------- WORDS ----------------
def amount_words(n):
    ones = ["","One","Two","Three","Four","Five","Six","Seven","Eight","Nine",
            "Ten","Eleven","Twelve","Thirteen","Fourteen","Fifteen",
            "Sixteen","Seventeen","Eighteen","Nineteen"]

    tens = ["","","Twenty","Thirty","Forty","Fifty","Sixty","Seventy","Eighty","Ninety"]

    def num_to_words(num):
        if num < 20:
            return ones[num]
        elif num < 100:
            return tens[num//10] + (" " + ones[num%10] if num%10 else "")
        elif num < 1000:
            return ones[num//100] + " Hundred" + (" " + num_to_words(num%100) if num%100 else "")
        elif num < 100000:
            return num_to_words(num//1000) + " Thousand" + (" " + num_to_words(num%1000) if num%1000 else "")
        elif num < 10000000:
            return num_to_words(num//100000) + " Lakh" + (" " + num_to_words(num%100000) if num%100000 else "")
        else:
            return num_to_words(num//10000000) + " Crore" + (" " + num_to_words(num%10000000) if num%10000000 else "")

    return num_to_words(int(n)) 
# ---------------- ROWS ----------------
def make_rows(items):
    rows = ""
    total = 0

    for it in items:
        name = it.get("name") or it.get("particular") or ""
        fees = float(it.get("fees", 0))
        paid = float(it.get("paid") or it.get("amt") or 0)

        total += paid

        rows += f"""
        <tr>
            <td class="left">{name}</td>
            <td>{fees:.2f}</td>
            <td>{paid:.2f}</td>
        </tr>
        """

    return rows, total

# ---------------- MAIN ----------------
def generate_receipt(
    data,
    items,
    open_pdf=True,
    whatsapp_number=None,
    direct_print=False,
    thermal_print=False
):

    # ✅ SAFETY FIX
    if not data:
        data = {}

    if not items:
        items = []

    template = load_template()
    fee_rows, total = make_rows(items)

    html = (
        template
        .replace("{{logo_src}}", get_logo())
        .replace("{{qr_src}}", make_qr(f"{data.get('receipt_no')} ₹{total}"))
        .replace("{{receipt_no}}", str(data.get("receipt_no","")))
        .replace("{{receipt_date}}", str(data.get("receipt_date","")))
        .replace("{{admission_no}}", str(data.get("admission_no","")))
        .replace("{{class_sec}}", str(data.get("class_sec","")))
        .replace("{{student_name}}", str(data.get("student_name","")))
        .replace("{{father_name}}", str(data.get("father_name","")))
        .replace("{{fee_rows}}", fee_rows)
        .replace("{{total_amount}}", f"{total:.2f}")
        .replace("{{amount_words}}", amount_words(int(total)))
        .replace("{{narration}}", str(data.get("narration","Cash")))
    )

    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    html_file = os.path.join(html_dir, f"receipt_{ts}.html")
    pdf_file = os.path.join(pdf_dir, f"receipt_{ts}.pdf")

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html)

    # ✅ PDF FIX (no cut)
    if open_pdf and config:
        options = {
        "page-width": "90mm",
        "page-height": "200mm",   # बड़ा रखो (cut नहीं होगा)
        "margin-top": "0mm",
        "margin-bottom": "0mm",
        "margin-left": "0mm",
        "margin-right": "0mm",
        "encoding": "UTF-8",
        "no-outline": None,
        "enable-local-file-access": "",
        "disable-smart-shrinking": "",
        "print-media-type": "",
        
     }
        pdfkit.from_file(
        html_file,
        pdf_file,
        configuration=config,
        options=options
      )

    webbrowser.open("file://" + os.path.abspath(html_file))

    return {"html": html_file, "pdf": pdf_file, "total": total}
# ---------------- COMPATIBILITY ----------------
def generate_and_open_receipt(folder, info, items, open_pdf=True, whatsapp_number=None):
    return generate_receipt(info, items, open_pdf, whatsapp_number)

# ---------------- TEST ----------------
if __name__ == "__main__":

    data = {
        "receipt_no": "3549",
        "receipt_date": "30-10-2025",
        "admission_no": "2467",
        "class_sec": "IX B",
        "student_name": "KARTIK",
        "father_name": "NARENDRA",
        "inst_bank": "Paytm",
        "narration": "Paytm"
    }

    items = [
        {
            "name": "Composite Fees August 2025",
            "fees": 2400,
            "fine": 0,
            "discount": 0,
            "paid": 2400
        }
    ]

    generate_receipt(data, items, open_pdf=True, thermal_print=True)