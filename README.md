# CineBook — Cinema Hall Ticket Selling System

A modular web application built for **CSE 3206 (Software Engineering Sessional)** following the **Incremental Process Model**.

## Features (5 Modules)
1. **User Authentication:** Registration, login, and role-based access (Customer & Admin).
2. **Movie & Showtime Management:** View movies/showtimes; Admin can add new movies.
3. **Seat Selection & Booking:** Interactive seat availability map with double-booking prevention.
4. **Pricing & Checkout:** Factory Method (Regular/VIP), Decorator (Popcorn/3D Glass), and Strategy (Standard/Student/Weekend) patterns with simulated payment.
5. **Ticket History & Cancellation:** View past bookings and cancel confirmed tickets.

## How to Run
```bash
pip install -r requirements.txt
python app.py

<!-- Testing hardcoded discount -->