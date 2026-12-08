"""
Tests for restocking order API endpoints.
"""
import json
from datetime import datetime, timedelta

import pytest

import mock_data


@pytest.fixture(autouse=True)
def isolated_restocking_store(tmp_path, monkeypatch):
    """Redirect restocking order writes to a temp file and start each test empty.

    The endpoint persists to server/data/restocking_orders.json; without this
    fixture the test run would write test orders into the real (committed) file.
    The in-memory list is shared by reference with main.py, so it is cleared in
    place rather than replaced.
    """
    store = tmp_path / "restocking_orders.json"
    store.write_text("[]\n")
    monkeypatch.setattr(mock_data, "RESTOCKING_ORDERS_FILE", str(store))
    saved = list(mock_data.restocking_orders)
    mock_data.restocking_orders.clear()
    yield store
    mock_data.restocking_orders.clear()
    mock_data.restocking_orders.extend(saved)


@pytest.fixture
def forecasts_by_sku(client):
    """Demand forecasts keyed by SKU, as served by the API."""
    response = client.get("/api/demand")
    return {f["item_sku"]: f for f in response.json()}


class TestRestockingOrderEndpoints:
    """Test suite for restocking order endpoints."""

    def test_get_restocking_orders_empty(self, client):
        """Test that the list is empty before any order is placed."""
        response = client.get("/api/restocking-orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_restocking_order(self, client, forecasts_by_sku):
        """Test placing a valid order returns 201 with a full order record."""
        payload = {
            "budget": 5000,
            "items": [
                {"sku": "WDG-001", "quantity": 10},
                {"sku": "GSK-203", "quantity": 20},
            ],
        }
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 201

        order = response.json()
        for field in ["id", "order_number", "items", "total_cost", "budget",
                      "status", "submitted_date", "lead_time_days", "expected_delivery"]:
            assert field in order
        assert order["status"] == "Submitted"
        assert order["order_number"].startswith("RST-")
        assert order["budget"] == 5000
        assert len(order["items"]) == 2

    def test_restocking_order_prices_from_server(self, client, forecasts_by_sku):
        """Test that line prices come from forecast data, ignoring client prices."""
        payload = {
            "budget": 5000,
            # unit_cost is not part of the request model and must be ignored
            "items": [{"sku": "WDG-001", "quantity": 10, "unit_cost": 0.01}],
        }
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 201

        line = response.json()["items"][0]
        expected_cost = forecasts_by_sku["WDG-001"]["unit_cost"]
        assert line["unit_cost"] == expected_cost
        assert line["name"] == forecasts_by_sku["WDG-001"]["item_name"]
        assert abs(line["line_total"] - expected_cost * 10) < 0.01

    def test_restocking_order_total_calculation(self, client):
        """Test that the order total equals the sum of line totals."""
        payload = {
            "budget": 5000,
            "items": [
                {"sku": "WDG-001", "quantity": 7},
                {"sku": "FLT-405", "quantity": 13},
                {"sku": "PSU-501", "quantity": 3},
            ],
        }
        order = client.post("/api/restocking-orders", json=payload).json()
        calculated = sum(line["line_total"] for line in order["items"])
        assert abs(order["total_cost"] - calculated) < 0.01

    def test_restocking_order_lead_time_is_max_item(self, client, forecasts_by_sku):
        """Test the order lead time is the longest item lead time."""
        skus = ["GSK-203", "MTR-304", "FLT-405"]
        payload = {"budget": 10000, "items": [{"sku": s, "quantity": 1} for s in skus]}
        order = client.post("/api/restocking-orders", json=payload).json()

        expected = max(forecasts_by_sku[s]["lead_time_days"] for s in skus)
        assert order["lead_time_days"] == expected

    def test_restocking_order_expected_delivery_calculation(self, client):
        """Test expected delivery is submitted date plus lead time."""
        payload = {"budget": 1000, "items": [{"sku": "WDG-001", "quantity": 1}]}
        order = client.post("/api/restocking-orders", json=payload).json()

        submitted = datetime.fromisoformat(order["submitted_date"])
        delivery = datetime.fromisoformat(order["expected_delivery"])
        assert delivery - submitted == timedelta(days=order["lead_time_days"])
        assert "T" in order["submitted_date"]

    def test_restocking_order_exactly_at_budget(self, client, forecasts_by_sku):
        """Test an order whose total equals the budget is accepted."""
        cost = forecasts_by_sku["GSK-203"]["unit_cost"]
        payload = {"budget": round(cost * 3, 2), "items": [{"sku": "GSK-203", "quantity": 3}]}
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 201

    def test_restocking_order_over_budget(self, client):
        """Test an order above the budget is rejected with 400."""
        payload = {"budget": 10, "items": [{"sku": "MTR-304", "quantity": 1}]}
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 400
        assert "exceeds budget" in response.json()["detail"].lower()

    def test_restocking_order_unknown_sku(self, client):
        """Test an unknown SKU is rejected with 400."""
        payload = {"budget": 1000, "items": [{"sku": "NOPE-999", "quantity": 1}]}
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 400
        assert "unknown sku" in response.json()["detail"].lower()

    def test_restocking_order_duplicate_sku(self, client):
        """Test the same SKU twice in one order is rejected with 400."""
        payload = {
            "budget": 1000,
            "items": [{"sku": "WDG-001", "quantity": 1}, {"sku": "WDG-001", "quantity": 2}],
        }
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 400
        assert "duplicate" in response.json()["detail"].lower()

    def test_restocking_order_empty_items(self, client):
        """Test an order with no items fails validation."""
        response = client.post("/api/restocking-orders", json={"budget": 1000, "items": []})
        assert response.status_code == 422

    @pytest.mark.parametrize("quantity", [0, -5])
    def test_restocking_order_non_positive_quantity(self, client, quantity):
        """Test zero or negative quantities fail validation."""
        payload = {"budget": 1000, "items": [{"sku": "WDG-001", "quantity": quantity}]}
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 422

    def test_restocking_order_negative_budget(self, client):
        """Test a negative budget fails validation."""
        payload = {"budget": -1, "items": [{"sku": "WDG-001", "quantity": 1}]}
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 422

    def test_rejected_order_is_not_stored(self, client, isolated_restocking_store):
        """Test that a rejected order leaves memory and disk unchanged."""
        client.post("/api/restocking-orders", json={"budget": 1, "items": [{"sku": "MTR-304", "quantity": 1}]})
        assert client.get("/api/restocking-orders").json() == []
        assert json.loads(isolated_restocking_store.read_text()) == []

    def test_get_restocking_orders_newest_first(self, client):
        """Test orders are listed newest first with sequential numbers."""
        for qty in (1, 2):
            client.post("/api/restocking-orders", json={"budget": 1000, "items": [{"sku": "WDG-001", "quantity": qty}]})
        # Same-second submits share a timestamp, so force distinct dates.
        mock_data.restocking_orders[0]["submitted_date"] = "2025-01-01T00:00:00"

        data = client.get("/api/restocking-orders").json()
        assert len(data) == 2
        assert data[0]["submitted_date"] >= data[1]["submitted_date"]
        assert {o["order_number"][-4:] for o in data} == {"0001", "0002"}

    def test_restocking_order_save_failure_rolls_back(self, client, monkeypatch):
        """Test a failed disk write returns 500 and leaves no order in memory."""
        def failing_save(_orders):
            raise OSError("disk full")
        monkeypatch.setattr(mock_data, "save_restocking_orders", failing_save)

        response = client.post(
            "/api/restocking-orders",
            json={"budget": 1000, "items": [{"sku": "WDG-001", "quantity": 1}]},
        )
        assert response.status_code == 500
        assert mock_data.restocking_orders == []

    def test_concurrent_restocking_orders_get_unique_ids(self, client, isolated_restocking_store):
        """Test simultaneous submits never share an id and all reach the file."""
        from concurrent.futures import ThreadPoolExecutor

        def submit(_):
            return client.post(
                "/api/restocking-orders",
                json={"budget": 1000, "items": [{"sku": "GSK-203", "quantity": 1}]},
            )

        with ThreadPoolExecutor(max_workers=8) as pool:
            responses = list(pool.map(submit, range(20)))

        assert all(r.status_code == 201 for r in responses)
        ids = [r.json()["id"] for r in responses]
        assert len(set(ids)) == 20
        assert len(json.loads(isolated_restocking_store.read_text())) == 20
        # No stray temp files left beside the store.
        assert [p.name for p in isolated_restocking_store.parent.iterdir()] == [isolated_restocking_store.name]

    def test_restocking_order_budget_rounded_to_cents(self, client, forecasts_by_sku):
        """Test a sub-cent budget (from JPY conversion) is stored rounded and never below the total."""
        cost = forecasts_by_sku["GSK-203"]["unit_cost"]
        # Just under the exact total by a fraction of a cent, as a JPY->USD conversion can produce.
        budget = cost * 2 - 0.001
        response = client.post(
            "/api/restocking-orders",
            json={"budget": budget, "items": [{"sku": "GSK-203", "quantity": 2}]},
        )
        assert response.status_code == 201
        order = response.json()
        assert order["budget"] == round(budget, 2)
        assert order["total_cost"] <= order["budget"]

    def test_restocking_order_persisted_to_file(self, client, isolated_restocking_store):
        """Test a placed order is written to the JSON store on disk."""
        order = client.post(
            "/api/restocking-orders",
            json={"budget": 1000, "items": [{"sku": "WDG-001", "quantity": 4}]},
        ).json()

        on_disk = json.loads(isolated_restocking_store.read_text())
        assert len(on_disk) == 1
        assert on_disk[0]["order_number"] == order["order_number"]
        assert on_disk[0]["items"][0]["quantity"] == 4
