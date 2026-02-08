from sqlalchemy import Column, Integer, TEXT, VARCHAR
from .base import Base
from sqlalchemy.orm import relationship

class Song(Base):
    __tablename__ = 'songs'

    id = Column(Integer, primary_key=True, index=True)
    song_url = Column(TEXT)
    thumbnail_url = Column(TEXT)
    artist = Column(TEXT)
    song_name = Column(VARCHAR(100))
    hex_code = Column(VARCHAR(6))

    favorites = relationship("Favorite", back_populates="song")
