from sqlalchemy import String, Float, Text, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin, generate_uuid


class SegmentVersion(Base, TimestampMixin):
    __tablename__ = "segment_versions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )
    segment_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("segments.id", ondelete="CASCADE"), nullable=False
    )
    audio_path: Mapped[str] = mapped_column(String(500), nullable=False)
    generation_params: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    duration_sec: Mapped[float | None] = mapped_column(Float, nullable=True)

    segment: Mapped["Segment"] = relationship("Segment", back_populates="versions")


from app.models.segment import Segment  # noqa: E402
