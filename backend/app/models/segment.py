from sqlalchemy import String, Integer, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from app.models.base import TimestampMixin, generate_uuid


class Segment(Base, TimestampMixin):
    __tablename__ = "segments"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )
    type: Mapped[str] = mapped_column(String(30), nullable=False)
    order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    lyrics: Mapped[str | None] = mapped_column(Text, nullable=True)
    prompt_override: Mapped[str | None] = mapped_column(Text, nullable=True)
    selected_version_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    project: Mapped["Project"] = relationship("Project", back_populates="segments")
    versions: Mapped[list["SegmentVersion"]] = relationship(
        "SegmentVersion", back_populates="segment", cascade="all, delete-orphan",
        order_by="SegmentVersion.created_at.desc()"
    )


from app.models.project import Project  # noqa: E402
from app.models.segment_version import SegmentVersion  # noqa: E402
