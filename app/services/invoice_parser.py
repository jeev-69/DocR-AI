import re

def parse_invoice(text: str):
    data = {}

    # Normalize text
    clean_text = " ".join(text.split())

    # ----------------------------
    # Invoice Number
    inv = re.search(r"Invoice#?\s*[:\-]?\s*(\d+)", clean_text, re.IGNORECASE)
    if inv:
        data["invoice_number"] = inv.group(1)

    # ----------------------------
    # Invoice Date
    date = re.search(r"Date\s*(\d{2}/\d{2}/\d{4})", clean_text)
    if date:
        data["invoice_date"] = date.group(1)

    # ----------------------------
    # Customer Name
    customer = re.search(r"Invoice to:\s*([A-Z][a-z]+\s[A-Z][a-z]+)", clean_text)
    if customer:
        data["customer_name"] = customer.group(1)

    # ----------------------------
    # Line Items
    items = []
    # Accept whole dollars or two decimal places, with optional thousands
    # grouping. Match the entire row so a malformed total is never truncated.
    amount = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{2})?"
    for line in text.split("\n"):
        m = re.fullmatch(
            rf"(.+?)\s+(\d+)\s+\$({amount})\s+\$({amount})",
            line.strip()
        )
        if m:
            items.append({
                "description": m.group(1).strip(),
                "quantity": int(m.group(2)),
                "unit_price": float(m.group(3).replace(",", "")),
                "total": float(m.group(4).replace(",", ""))
            })

    if items:
        data["line_items"] = items

    # ----------------------------
    # Subtotal
    subtotal = re.search(r"Subtotal\s*\$([\d,.]+)", clean_text, re.IGNORECASE)
    if subtotal:
        data["subtotal"] = float(subtotal.group(1).replace(",", ""))

    # ----------------------------
    # Tax (SAFE — does not capture Total)
    tax = re.search(
        r"Tax\s*\(?\d*%?\)?\s*\$([\d,.]+)",
        clean_text,
        re.IGNORECASE
    )
    if tax:
        data["tax"] = float(tax.group(1).replace(",", ""))
    else:
        data["tax"] = 0.0

    # ----------------------------
    # Total Amount
    total = re.search(r"\bTotal\s*\$([\d,.]+)", clean_text, re.IGNORECASE)
    if total:
        data["total_amount"] = float(total.group(1).replace(",", ""))

    # ----------------------------
    # Currency
    data["currency"] = "USD"

    return data
