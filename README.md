# User Payout Management System

A Low-Level Design (LLD) implementation of an **Affiliate User Payout Management System** that manages advance payouts, final payouts after reconciliation, withdrawals, and failed payout recovery.

This project is developed as part of the **SDE Intern Assignment**.

---

# Problem Statement

Affiliate sales are initially created with the **Pending** status.

The system should:

- Provide users with an **Advance Payout** equal to **10%** of all eligible pending sales.
- Ensure that the same sale never receives the advance payout more than once.
- Allow an administrator to reconcile sales by marking them as:
  - Approved
  - Rejected
- Calculate the user's final payout after reconciliation.
- Restrict users to **one withdrawal every 24 hours**.
- Recover failed payouts by restoring the amount to the user's withdrawable balance.

---

# Features

- User Management
- Affiliate Sales Management
- Advance Payout Processing
- Sale Reconciliation
- Final Payout Calculation
- Withdrawal Management
- Failed Payout Recovery
- REST APIs
- Modular OOP Design
- Database Normalization
- Edge Case Handling

---

# Business Rules

## 1. Advance Payout

- Every Pending sale receives **10%** advance payout.
- Advance payout is transferred only once.
- Multiple executions of the payout job should never duplicate payments.

---

## 2. Final Payout

### Approved Sale

Final Payout = Earning − Advance Paid

Example

```
Earning = ₹100

Advance = ₹10

Final = ₹90
```

### Rejected Sale

Advance amount becomes a negative adjustment.

Example

```
Earning = ₹100

Advance = ₹10

Adjustment = -₹10
```

---

## 3. Withdrawal

- Only one withdrawal every 24 hours.
- User can withdraw only the available withdrawable balance.

---

## 4. Failed Payout Recovery

If payment status becomes:

- Failed
- Cancelled
- Rejected

The system:

- Credits money back to withdrawable balance
- Allows another withdrawal request

---

# System Architecture

```text
                 User
                   │
                   ▼
                Sales
                   │
                   ▼
      Advance Payout Service
                   │
                   ▼
          Reconciliation
         /             \
 Approved               Rejected
     │                     │
     ▼                     ▼
Final Payout       Negative Adjustment
     │
     ▼
 Withdrawal Service
     │
     ▼
 Payment Gateway
     │
 ┌───┴─────────────┐
 │                 │
Success        Failed
                  │
                  ▼
          Recovery Service
```

---

# Project Structure

```text
project/
│
├── app.py
│
├── models/
│   ├── user.py
│   ├── sale.py
│   ├── payout.py
│   └── withdrawal.py
│
├── services/
│   ├── payout_calculator.py
│   ├── advance_payout_service.py
│   ├── reconciliation_service.py
│   ├── withdrawal_service.py
│   └── recovery_service.py
│
├── repositories/
│
├── controllers/
│
├── routes/
│
├── database/
│
├── utils/
│
├── tests/
│
└── README.md
```

---

# UML Design

```text
                                        <<abstract>>
+-------------------------------------------------------------+
|                         Payout                              |
+-------------------------------------------------------------+
| - payoutId : UUID                                           |
| - amount : Decimal                                          |
| - status : PayoutStatus                                     |
| - createdAt : DateTime                                      |
+-------------------------------------------------------------+
| + process()                                                 |
| + complete()                                                |
| + fail()                                                    |
+-------------------------------------------------------------+
             ▲
             │ Generalization (Inheritance)
      ┌──────┼──────────────┐
      │      │              │
      │      │              │
+-------------+   +--------------+   +----------------+
|AdvancePayout|   | FinalPayout  |   |RecoveryPayout  |
+-------------+   +--------------+   +----------------+
|+process()   |   |+process()    |   |+process()      |
+-------------+   +--------------+   +----------------+



+------------------------------------------------------------+
|                          User                              |
+------------------------------------------------------------+
| - userId                                                   |
| - name                                                     |
| - walletBalance                                            |
| - withdrawableBalance                                      |
| - lastWithdrawal                                           |
+------------------------------------------------------------+
| + updateWallet()                                           |
| + withdraw()                                               |
+------------------------------------------------------------+

        ◇ Aggregation (User has many Sales)
                     1
User --------------------------------------* Sale


+------------------------------------------------------------+
|                          Sale                              |
+------------------------------------------------------------+
| - saleId                                                   |
| - brand                                                    |
| - earning                                                  |
| - status                                                   |
| - advancePaid                                              |
| - advanceTransferred                                       |
+------------------------------------------------------------+
| + approve()                                                |
| + reject()                                                 |
+------------------------------------------------------------+

        ◆ Composition (Sale owns its Payout records)

                 1
Sale ♦--------------------------------------* Payout



+------------------------------------------------------------+
|                  Withdrawal                               |
+------------------------------------------------------------+
| - withdrawalId                                             |
| - amount                                                   |
| - status                                                   |
| - createdAt                                                |
+------------------------------------------------------------+
| + initiate()                                               |
+------------------------------------------------------------+

        ◇ Aggregation

User ---------------------------------------* Withdrawal



+------------------------------------------------------------+
|             AdvancePayoutService                           |
+------------------------------------------------------------+
| + processAdvancePayout()                                  |
+------------------------------------------------------------+

                - - - - Dependency

AdvancePayoutService - - - - - -> Sale

AdvancePayoutService - - - - - -> AdvancePayout

AdvancePayoutService - - - - - -> PaymentGateway

AdvancePayoutService - - - - - -> PayoutCalculator



+------------------------------------------------------------+
|            ReconciliationService                           |
+------------------------------------------------------------+
| + reconcileSale()                                          |
| + calculateFinalPayout()                                   |
+------------------------------------------------------------+

ReconciliationService - - - - -> Sale

ReconciliationService - - - - -> FinalPayout

ReconciliationService - - - - -> PayoutCalculator



+------------------------------------------------------------+
|               WithdrawalService                            |
+------------------------------------------------------------+
| + withdraw()                                               |
+------------------------------------------------------------+

WithdrawalService - - - -> User

WithdrawalService - - - -> Withdrawal

WithdrawalService - - - -> PaymentGateway



+------------------------------------------------------------+
|                 RecoveryService                            |
+------------------------------------------------------------+
| + recoverFailedPayout()                                    |
+------------------------------------------------------------+

RecoveryService - - - -> RecoveryPayout

RecoveryService - - - -> User



+------------------------------------------------------------+
|               PayoutCalculator                             |
+------------------------------------------------------------+
| + calculateAdvance()                                       |
| + calculateFinal()                                         |
| + calculateAdjustment()                                    |
+------------------------------------------------------------+



+------------------------------------------------------------+
|                PaymentGateway                              |
+------------------------------------------------------------+
| + sendPayment()                                            |
| + checkStatus()                                            |
+------------------------------------------------------------+
```

---

# Database Schema

## Users

| Field | Type |
|--------|------|
| user_id | UUID |
| name | VARCHAR |
| wallet_balance | DECIMAL |
| withdrawable_balance | DECIMAL |
| last_withdrawal | TIMESTAMP |

---

## Sales

| Field | Type |
|--------|------|
| sale_id | UUID |
| user_id | UUID |
| brand | VARCHAR |
| earning | DECIMAL |
| status | ENUM |
| advance_paid | DECIMAL |
| advance_transferred | BOOLEAN |

---

## Payouts

| Field | Type |
|--------|------|
| payout_id | UUID |
| user_id | UUID |
| sale_id | UUID |
| amount | DECIMAL |
| payout_type | ENUM |
| payout_status | ENUM |
| created_at | TIMESTAMP |

---

## Withdrawals

| Field | Type |
|--------|------|
| withdrawal_id | UUID |
| user_id | UUID |
| amount | DECIMAL |
| status | ENUM |
| created_at | TIMESTAMP |

---

# API Documentation & Interactive Testing

FastAPI automatically generates a live, interactive Swagger UI where you can view and test all the API endpoints directly in your browser.

👉 **Live Testing Link:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

# APIs

## Sales

```text
POST   /sales
GET    /sales
PATCH  /sales/{id}/approve
PATCH  /sales/{id}/reject
```

---

## Advance Payout

```text
POST /advance-payout/process
```

---

## Reconciliation

```text
POST /reconciliation
```

---

## Wallet

```text
GET /wallet/{userId}
```

---

## Withdraw

```text
POST /withdraw
```

---

## Recovery

```text
POST /recover
```

---

# Technologies Used

- Python
- FastAPI
- SQLite
- SQLAlchemy
- REST API
- Object-Oriented Programming
- Git & GitHub

---

# OOP Principles

This project follows:

- Encapsulation
- Abstraction
- Single Responsibility Principle
- Separation of Concerns
- Service Layer Pattern
- Repository Pattern

---

# Edge Cases Handled

- Duplicate advance payout prevention
- Reconciliation performed only once
- Approved sale after advance payout
- Rejected sale adjustment
- Multiple withdrawal attempts within 24 hours
- Failed payment recovery
- Insufficient balance
- Invalid sale status
- Duplicate payment gateway callbacks
- Concurrent payout requests

---

# Future Improvements

- JWT Authentication
- Role-based Authorization
- Event-driven architecture using Kafka/RabbitMQ
- Background Scheduler (Cron/Celery)
- Redis Caching
- Notification Service
- Audit Logs
- Docker Deployment
- CI/CD Pipeline

---

# Author

**Yashvender Singh**

B.Tech Information Technology


