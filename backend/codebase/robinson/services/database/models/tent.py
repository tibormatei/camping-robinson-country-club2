from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from robinson.services.database.base_orm import BaseOrm
from robinson.services.database.models.tent_price import TentPriceTable


class TentTable(BaseOrm):
    """
    ORM model for tent capacities referencing a price.
    """

    __tablename__ = "tent"

    capacity: Mapped[str] = mapped_column(String(10), primary_key=True)
    price_id: Mapped[int] = mapped_column(Integer, ForeignKey("tent_price.id", ondelete="RESTRICT"), nullable=False)

    tent_price: Mapped[TentPriceTable] = relationship(lazy="joined")
