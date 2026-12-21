from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from robinson.services.database.base_orm import BaseOrm


class TrailerTable(BaseOrm):
    """
    ORM model for the trailer prices table.
    """

    __tablename__ = "trailer"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    trailer_capacity: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)
    lei_price: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    eur_price: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
