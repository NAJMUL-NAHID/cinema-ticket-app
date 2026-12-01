import pytest
from patterns import (
    TicketFactory, PopcornAddon, Glasses3DAddon,
    StandardPricing, StudentPricing, WeekendPricing
)

def test_factory_creates_regular_and_vip():
    reg = TicketFactory.create_ticket("REGULAR", 500)
    vip = TicketFactory.create_ticket("VIP", 500)
    assert reg.get_cost() == 500
    assert vip.get_cost() == 700
    assert "VIP" in vip.get_description()

def test_factory_invalid_type_raises():
    with pytest.raises(ValueError):
        TicketFactory.create_ticket("INVALID", 500)

def test_decorator_adds_popcorn_and_3d():
    ticket = TicketFactory.create_ticket("REGULAR", 500)
    ticket = PopcornAddon(ticket)
    ticket = Glasses3DAddon(ticket)
    assert ticket.get_cost() == 750
    assert "Popcorn" in ticket.get_description()
    assert "3D Glass" in ticket.get_description()

def test_pricing_strategies():
    assert StandardPricing().apply_discount(500) == 500
    assert StudentPricing().apply_discount(500) == 400.0
    assert WeekendPricing().apply_discount(500) == 550.0