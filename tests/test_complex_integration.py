from src.models import ApartmentSettlement
from src.models import TenantSettlement
from src.manager import Manager
from src.models import Parameters
from src.models import Bill
import pytest

def test_get_apartment_costs():
    parameters = Parameters()
    manager = Manager(parameters)
    assert manager.get_apartment_costs("apart-polanka", 2025, 1) == 910.0
    assert manager.get_apartment_costs("apart-polanka", 2025, 2) == 0.0
    assert manager.get_apartment_costs("apart-polanka", 2024, 1) == 0.0
    assert manager.get_apartment_costs("A2", 2025, 1) == None

def test_apartment_costs_with_optional_parameters():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2025-03-15',
        settlement_year=2025,
        settlement_month=2,
        amount_pln=1250.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-03-15',
        settlement_year=2024,
        settlement_month=2,
        amount_pln=1150.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-02-02',
        settlement_year=2024,
        settlement_month=1,
        amount_pln=222.0,
        type='electricity'
    ))

    costs = manager.get_apartment_costs('apartment-1', 2024, 1)
    assert costs is None

    costs = manager.get_apartment_costs('apart-polanka', 2024, 3)
    assert costs == 0.0

    costs = manager.get_apartment_costs('apart-polanka', 2024, 1)
    assert costs == 222.0

    costs = manager.get_apartment_costs('apart-polanka', 2025, 1)
    assert costs == 910.0
    
    costs = manager.get_apartment_costs('apart-polanka', 2024, 2)
    assert costs == 1150.0

def test_TDD_Correctness():
    parameters = Parameters()
    manager = Manager(parameters)
    settlement = manager.payout_for_apartment("apart-polanka", 2025, 1)
    assert settlement is not None
    assert isinstance(settlement, ApartmentSettlement)
    assert settlement.apartment == "apart-polanka"
    assert settlement.year == 2025
    assert settlement.month == 1
    assert settlement.total_bills_pln == 910.0
    assert settlement.total_rent_pln == 7500.0 
    assert settlement.total_due_pln == 1090.0
    settlement2 = manager.payout_for_apartment("apart-polanka", 2025, 2)
    assert settlement2.total_bills_pln == 100.0
    settlement3 = manager.payout_for_apartment("apart-polanka", 2024, 1)
    assert settlement3.total_bills_pln == 0.0
    settlement4 = manager.payout_for_apartment("no-apartment", 2025, 1)
    assert settlement4 is None or settlement4.total_bills_pln == 0.0

from src.models import Parameters, Tenant, Bill, TenantSettlement
from src.manager import Manager


def test_TDD_tenant_settlement():
    manager = Manager(Parameters())

    # 🔧 kontrolowane dane (2 najemców)
    manager.tenants = {
        "t1": Tenant(
            name="Jan",
            apartment="apart-polanka",
            room="1",
            rent_pln=1000,
            deposit_pln=1000,
            date_agreement_from="2025-01-01",
            date_agreement_to="2025-12-31"
        ),
        "t2": Tenant(
            name="Anna",
            apartment="apart-polanka",
            room="2",
            rent_pln=1000,
            deposit_pln=1000,
            date_agreement_from="2025-01-01",
            date_agreement_to="2025-12-31"
        )
    }

    # 🔧 rachunki
    manager.bills = [
        Bill(
            apartment="apart-polanka",
            date_due="2025-01-10",
            settlement_year=2025,
            settlement_month=1,
            amount_pln=1000.0,
            type="rent"
        )
    ]

    settlements = manager.payout_for_tenants("apart-polanka", 2025, 1)

    assert settlements is not None
    assert isinstance(settlements, list)
    assert len(settlements) == 2

    for s in settlements:
        assert isinstance(s, TenantSettlement)
        assert s.apartment_settlement == "apart-polanka"
        assert s.year == 2025
        assert s.month == 1
        assert s.bills_pln == 500.0   # 1000 / 2

    # 👉 TEST: 1 najemca
    manager.tenants = {
        "t1": manager.tenants["t1"]
    }

    settlements = manager.payout_for_tenants("apart-polanka", 2025, 1)

    assert len(settlements) == 1
    assert settlements[0].bills_pln == 1000.0

    # 👉 TEST: brak najemców
    manager.tenants = {}

    settlements = manager.payout_for_tenants("apart-polanka", 2025, 1)

    assert settlements == [] or settlements is None