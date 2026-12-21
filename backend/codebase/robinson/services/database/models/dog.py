from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column

from robinson.services.database.base_orm import BaseOrm


class DogTable(BaseOrm):
    """
    ORM model for the dog prices table.
    """

    __tablename__ = "dog"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    lei_price_per_night: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    eur_price_per_night: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
