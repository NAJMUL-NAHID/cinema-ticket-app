import pytest
from unittest.mock import MagicMock
from services import BookingService

def test_booking_service_success_with_mocks():
    mock_payment = MagicMock()
    mock_payment.charge.return_value = True

    mock_notifier = MagicMock()
    mock_notifier.send_confirmation.return_value = "Ticket sent"

    service = BookingService(mock_payment, mock_notifier)
    result = service.process_payment_and_notify(1, "najmul", "A1", 650.0)

    mock_payment.charge.assert_called_once_with(1, 650.0)
    mock_notifier.send_confirmation.assert_called_once_with("najmul", "A1", 650.0)
    assert result == "Ticket sent"

def test_booking_service_fails_when_payment_rejected():
    mock_payment = MagicMock()
    mock_payment.charge.return_value = False
    mock_notifier = MagicMock()

    service = BookingService(mock_payment, mock_notifier)
    with pytest.raises(RuntimeError, match="Payment failed"):
        service.process_payment_and_notify(1, "najmul", "A1", 650.0)

    mock_notifier.send_confirmation.assert_not_called()