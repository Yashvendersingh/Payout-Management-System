"""
Shared test fixtures for the Payout Management System test suite.
Uses an in-memory SQLite database for test isolation.
"""
import sys
import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db import Base
from models.user import User
from models.sale import Sale
from models.payout import Payout
from models.withdrawal import Withdrawal


TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def db():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def sample_user(db):
    """Create a sample user for testing."""
    user = User(name="john_doe")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def sample_sales(db, sample_user):
    """Create 3 sample sales (₹40 each) matching the assignment example."""
    sales = []
    for brand in ["brand_1", "brand_2", "brand_3"]:
        sale = Sale(
            user_id=sample_user.user_id,
            brand=brand,
            earning=40.0
        )
        db.add(sale)
        sales.append(sale)
    db.commit()
    for sale in sales:
        db.refresh(sale)
    return sales
