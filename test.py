"""
Tests for Student Expense Tracker
==================================
Run with:  python -m pytest test_expense_tracker.py -v
"""

import json
import os
import pytest
from unittest.mock import patch, mock_open

# ── Import the module under test ─────────────────────────────────────────────
import importlib.util, sys

spec = importlib.util.spec_from_file_location(
    "expense_tracker", os.path.join(os.path.dirname(__file__), "expense_tracker.py")
)
mod = importlib.util.load_from_spec = None  # noqa
import expense_tracker as et


# ── Helpers ───────────────────────────────────────────────────────────────────
def fresh_data():
    return {"expenses": [], "budget": {}}


# ── Tests ─────────────────────────────────────────────────────────────────────
class TestLoadSaveData:
    def test_load_returns_defaults_when_no_file(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        data = et.load_data()
        assert data == {"expenses": [], "budget": {}}

    def test_save_and_reload(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        sample = {"expenses": [{"id": 1, "amount": 50.0}], "budget": {"2024-01": 2000}}
        et.save_data(sample)
        reloaded = et.load_data()
        assert reloaded == sample


class TestAddExpense:
    def test_add_single_expense(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        data = fresh_data()
        inputs = iter(["150", "1", "Lunch", "2024-06-15"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        et.add_expense(data)
        assert len(data["expenses"]) == 1
        exp = data["expenses"][0]
        assert exp["amount"] == 150.0
        assert exp["category"] == "Food & Canteen"
        assert exp["date"] == "2024-06-15"

    def test_expense_id_increments(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        data = fresh_data()
        for price, label in [("100", "1"), ("200", "2")]:
            inputs = iter([price, label, "", "2024-06-15"])
            monkeypatch.setattr("builtins.input", lambda _, it=inputs: next(it))
            et.add_expense(data)
        assert data["expenses"][0]["id"] == 1
        assert data["expenses"][1]["id"] == 2

    def test_budget_warning_over(self, capsys, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        data = fresh_data()
        data["budget"]["2024-06"] = 100.0
        # Add expense that exceeds budget
        inputs = iter(["200", "1", "Big Meal", "2024-06-15"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        et.add_expense(data)
        captured = capsys.readouterr()
        assert "exceeded" in captured.out.lower() or "warning" in captured.out.lower()


class TestSetBudget:
    def test_budget_stored_correctly(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        data = fresh_data()
        inputs = iter(["2024-06", "3000"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        et.set_budget(data)
        assert data["budget"]["2024-06"] == 3000.0


class TestDeleteExpense:
    def test_delete_existing(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        data = {"expenses": [{"id": 1, "amount": 50.0, "date": "2024-06-15", "category": "Food & Canteen"}], "budget": {}}
        inputs = iter(["1", "y"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        et.delete_expense(data)
        assert len(data["expenses"]) == 0

    def test_delete_nonexistent(self, capsys, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        data = fresh_data()
        monkeypatch.setattr("builtins.input", lambda _: "99")
        et.delete_expense(data)
        captured = capsys.readouterr()
        assert "no expense" in captured.out.lower() or "not found" in captured.out.lower()


class TestExportCSV:
    def test_csv_created(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        data = {
            "expenses": [
                {"id": 1, "date": "2024-06-15", "category": "Food & Canteen", "amount": 120.0, "description": "Lunch"}
            ],
            "budget": {},
        }
        monkeypatch.setattr("builtins.input", lambda _: "test_output")
        et.export_csv(data)
        assert os.path.exists(tmp_path / "test_output.csv")


class TestCategories:
    def test_categories_list_not_empty(self):
        assert len(et.CATEGORIES) > 0

    def test_categories_are_strings(self):
        assert all(isinstance(c, str) for c in et.CATEGORIES)