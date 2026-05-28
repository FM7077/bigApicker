import unittest

from app.services.data_provider.normalizer import normalize_code, normalize_date, normalize_stock_row, to_float


class NormalizerTest(unittest.TestCase):
    def test_normalize_code(self) -> None:
        self.assertEqual(normalize_code("600000"), "600000.SH")
        self.assertEqual(normalize_code("000001"), "000001.SZ")
        self.assertEqual(normalize_code("300750.sz"), "300750.SZ")

    def test_normalize_date(self) -> None:
        self.assertEqual(normalize_date("20260528"), "2026-05-28")
        self.assertEqual(normalize_date("2026/05/28"), "2026-05-28")

    def test_to_float(self) -> None:
        self.assertEqual(to_float("10.01%"), 10.01)
        self.assertIsNone(to_float("--"))

    def test_normalize_stock_row(self) -> None:
        row = normalize_stock_row({"代码": "000001", "名称": "平安银行"})
        self.assertEqual(row["code"], "000001.SZ")
        self.assertEqual(row["exchange"], "SZ")
        self.assertFalse(row["is_st"])


if __name__ == "__main__":
    unittest.main()
