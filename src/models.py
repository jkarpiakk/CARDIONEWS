from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Table,
    ForeignKey,
    create_engine,
    UniqueConstraint,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

from src.config import DATABASE_URL

Base = declarative_base()

article_tag = Table(
    "article_tag",
    Base.metadata,
    Column("article_id", Integer, ForeignKey("articles.id"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True),
)

class Article(Base):
    __tablename__ = "articles"
    id = Column(Integer, primary_key=True)
    title = Column(String(1024), nullable=False)
    abstract = Column(Text)
    link = Column(String(2048), nullable=False)
    source = Column(String(256))
    doi = Column(String(256), index=True)
    published_at = Column(DateTime, default=datetime.utcnow)
    fetched_at = Column(DateTime, default=datetime.utcnow)
    score = Column(Integer, default=0)
    tags = relationship("Tag", secondary=article_tag, back_populates="articles")
    __table_args__ = (UniqueConstraint('link', name='uq_article_link'),)

class Tag(Base):
    __tablename__ = "tags"
    id = Column(Integer, primary_key=True)
    name = Column(String(128), unique=True, nullable=False)
    articles = relationship("Article", secondary=article_tag, back_populates="tags")

engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, future=True)

def init_db():
    Base.metadata.create_all(bind=engine)