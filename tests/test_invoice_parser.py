import unittest

from app.services.invoice_parser import parse_invoice


class InvoiceLineItemTests(unittest.TestCase):
    def test_decimal_prices_preserve_cents(self):
        invoice = parse_invoice("Design work 2 $19.95 $39.90")
        self.assertEqual(invoice.get("line_items"), [{
            "description": "Design work", "quantity": 2,
            "unit_price": 19.95, "total": 39.90,
        }])

    def test_whole_unit_price_does_not_truncate_decimal_total(self):
        invoice = parse_invoice("Service 1 $20 $20.50")
        self.assertEqual(invoice["line_items"][0]["total"], 20.50)

    def test_grouped_prices_and_multiple_rows(self):
        invoice = parse_invoice(
            "Equipment 2 $1,200.50 $2,401.00\nCable 3 $10 $30"
        )
        self.assertEqual(invoice.get("line_items"), [
            {"description": "Equipment", "quantity": 2,
             "unit_price": 1200.50, "total": 2401.00},
            {"description": "Cable", "quantity": 3,
             "unit_price": 10.0, "total": 30.0},
        ])

    def test_malformed_amounts_are_not_partially_parsed(self):
        for row in (
            "Service 1 $20 $20.999",
            "Service 1 $20 $2,00.00",
            "Service 1 $20 $20.00oops",
        ):
            with self.subTest(row=row):
                self.assertNotIn("line_items", parse_invoice(row))


if __name__ == "__main__":
    unittest.main()
