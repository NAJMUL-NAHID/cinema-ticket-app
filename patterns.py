from abc import ABC, abstractmethod

# 1. FACTORY METHOD PATTERN (Creational)
class BaseTicket(ABC):
    @abstractmethod
    def get_cost(self) -> float:
        pass

    @abstractmethod
    def get_description(self) -> str:
        pass

class RegularTicket(BaseTicket):
    def __init__(self, base_price: float):
        self.base_price = base_price

    def get_cost(self) -> float:
        return self.base_price

    def get_description(self) -> str:
        return "Regular Ticket"

class VIPTicket(BaseTicket):
    def __init__(self, base_price: float):
        self.base_price = base_price

    def get_cost(self) -> float:
        return self.base_price + 200.0

    def get_description(self) -> str:
        return "VIP Recliner Ticket"

class TicketFactory:
    @staticmethod
    def create_ticket(ticket_type: str, base_price: float) -> BaseTicket:
        if ticket_type == "VIP":
            return VIPTicket(base_price)
        elif ticket_type == "REGULAR":
            return RegularTicket(base_price)
        raise ValueError(f"Invalid ticket type: {ticket_type}")


# 2. DECORATOR PATTERN (Structural)
class TicketDecorator(BaseTicket):
    def __init__(self, ticket: BaseTicket):
        self._ticket = ticket

    def get_cost(self) -> float:
        return self._ticket.get_cost()

    def get_description(self) -> str:
        return self._ticket.get_description()

class PopcornAddon(TicketDecorator):
    def get_cost(self) -> float:
        return self._ticket.get_cost() + 150.0

    def get_description(self) -> str:
        return self._ticket.get_description() + " + Popcorn"

class Glasses3DAddon(TicketDecorator):
    def get_cost(self) -> float:
        return self._ticket.get_cost() + 100.0

    def get_description(self) -> str:
        return self._ticket.get_description() + " + 3D Glass"


# 3. STRATEGY PATTERN (Behavioral)
class PricingStrategy(ABC):
    @abstractmethod
    def apply_discount(self, amount: float) -> float:
        pass

class StandardPricing(PricingStrategy):
    def apply_discount(self, amount: float) -> float:
        return amount

class StudentPricing(PricingStrategy):
    def apply_discount(self, amount: float) -> float:
        return round(amount * 0.80, 2)  # 20% off

class WeekendPricing(PricingStrategy):
    def apply_discount(self, amount: float) -> float:
        return round(amount * 1.10, 2)  # 10% weekend surcharge

def get_pricing_strategy(name: str) -> PricingStrategy:
    strategies = {
        "STANDARD": StandardPricing(),
        "STUDENT": StudentPricing(),
        "WEEKEND": WeekendPricing(),
    }
    return strategies.get(name, StandardPricing())