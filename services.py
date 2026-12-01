class PaymentGateway:
    def charge(self, user_id: int, amount: float) -> bool:
        # Simulated external payment gateway (e.g., bKash/Card)
        if amount <= 0:
            return False
        return True

class NotificationService:
    def send_confirmation(self, username: str, seat_no: str, total: float) -> str:
        return f"Ticket sent to {username}: Seat {seat_no} ({total} BDT)"

class BookingService:
    def __init__(self, payment_gateway: PaymentGateway, notifier: NotificationService):
        self.payment_gateway = payment_gateway
        self.notifier = notifier

    def process_payment_and_notify(self, user_id: int, username: str, seat_no: str, total: float):
        if not self.payment_gateway.charge(user_id, total):
            raise RuntimeError("Payment failed")
        return self.notifier.send_confirmation(username, seat_no, total)