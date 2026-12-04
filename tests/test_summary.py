from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import summary_service as service

def test_monthly_totals():
    result = service.handle({'action': 'summarize', 'month': '2026-12', 'expenses': [
        {'category': 'Food', 'date': '2026-12-03', 'amount': 45.5},
        {'category': 'Transportation', 'date': '2026-12-02', 'amount': 35},
        {'category': 'Food', 'date': '2026-11-02', 'amount': 12}]})
    assert result['total'] == 80.5
    assert result['by_category']['Food'] == 45.5

def test_empty_month():
    result = service.handle({'action': 'summarize', 'month': '2026-12', 'expenses': []})
    assert result['total'] == 0
