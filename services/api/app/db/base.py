
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Shared SQLAlchemy declarative base.

    All BetWise AI database models inherit from this class.
    """
    pass
