from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column

from robinson.services.database.base_orm import BaseOrm


class TentPriceTable(BaseOrm):
    """
    ORM model for the tent prices table.
    """

    __tablename__ = "tent_price"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    lei_price_per_person: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    eur_price_per_person: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
