from src.models import Apartment
from src.manager import Manager
from src.models import Parameters
import pytest

def test_get_apartment_costs():
    parameters = Parameters()
    manager = Manager(parameters)
    assert manager.get_apartment_costs("apart-polanka", 2025, 1) == 910.0
    assert manager.get_apartment_costs("apart-polanka", 2025, 2) == 0.0
    assert manager.get_apartment_costs("apart-polanka", 2024, 1) == 0.0
    assert manager.get_apartment_costs("A2", 2025, 1) == 0.0