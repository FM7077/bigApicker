import unittest
from datetime import date as date_type

from fastapi.testclient import TestClient

from app.api.routes.ingest import _clear_trade_date
from app.core.database import SessionLocal
from app.main import app


class APITest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app)

    def test_health_and_docs(self) -> None:
        self.assertEqual(self.client.get("/health").status_code, 200)
        self.assertEqual(self.client.get("/docs").status_code, 200)

    def test_market_and_rankings(self) -> None:
        self.assertEqual(self.client.get("/api/market/overview").status_code, 200)
        response = self.client.get("/api/rankings")
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)

    def test_enhancement_endpoints(self) -> None:
        self.assertEqual(self.client.get("/api/settings/scoring").status_code, 200)
        watchlist = self.client.put("/api/watchlist", json={"codes": ["600969.SH", "002137.SZ"]})
        self.assertEqual(watchlist.status_code, 200)
        csv_response = self.client.get("/api/export/rankings.csv")
        self.assertEqual(csv_response.status_code, 200)
        self.assertIn("text/csv", csv_response.headers["content-type"])
        self.assertEqual(self.client.get("/api/history/compare").status_code, 200)
        self.assertEqual(self.client.get("/api/backtest/summary").status_code, 200)
        self.assertEqual(self.client.get("/api/strategy/stats").status_code, 200)

    def test_job_endpoints(self) -> None:
        self.assertEqual(self.client.get("/api/jobs/trading-day").status_code, 200)
        self.assertEqual(self.client.get("/api/jobs/runs").status_code, 200)

    def test_hermes_ingest_rankings(self) -> None:
        payload = {
            "trade_date": "2099-01-01",
            "source": "hermes-test",
            "replace": True,
            "items": [
                {
                    "code": "600000.SH",
                    "name": "测试银行",
                    "total_score": 81.5,
                    "grade": "A",
                    "latest_price": 10.2,
                    "pct_change": 5.6,
                    "sector": "银行",
                    "concepts": ["金融"],
                    "factors": {
                        "auction": 80,
                        "theme": 75,
                        "limit_up": 60,
                        "volume_price": 82,
                        "sector": 78,
                        "capital": 88,
                    },
                    "reason": "Hermes 写入测试",
                }
            ],
        }
        response = self.client.post("/api/ingest/hermes/rankings", json=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["saved_scores"], 1)

        rankings = self.client.get("/api/rankings?date=2099-01-01").json()
        self.assertEqual(rankings[0]["code"], "600000.SH")
        self.assertEqual(rankings[0]["total_score"], 81.5)
        db = SessionLocal()
        try:
            _clear_trade_date(db, date_type.fromisoformat("2099-01-01"))
            db.commit()
        finally:
            db.close()


if __name__ == "__main__":
    unittest.main()
