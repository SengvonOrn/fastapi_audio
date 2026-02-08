# app/service/song_service.py

import uuid
import os
from dotenv import load_dotenv
import cloudinary
import cloudinary.uploader
from sqlalchemy.ext.asyncio import AsyncSession, session
from sqlalchemy.orm import joinedload
from sqlalchemy import select
from fastapi import UploadFile, HTTPException
from app.models.song import Song
from app.models.favorite import Favorite

load_dotenv()

# Configure Cloudinary
cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True
)


class SongService:
    """Service class for handling song operations"""
    
    @staticmethod
    async  def upload_song(
        song_url: UploadFile,
        thumbnail_url: UploadFile,
        artist: str,
        song_name: str,
        hex_code: str,
        db: AsyncSession
    ) -> dict:
        """Upload a new song with thumbnail to Cloudinary"""
        try:
           

        #  uuid  => use for create id like as text generate  if not it will get auto 1 ot a,b
            
            # Upload audio file
            song_res = cloudinary.uploader.upload(
                song_url.file,
                resource_type="video",
                folder=f"songs"
            )
            
            # Upload thumbnail
            thumbnail_res = cloudinary.uploader.upload(
                thumbnail_url.file,
                resource_type="image",
                folder=f"songs"
            )
            
            # Create song record
            new_song = Song(
                song_url=song_res['secure_url'],
                thumbnail_url=thumbnail_res['secure_url'],
                artist=artist,
                song_name=song_name,
                hex_code=hex_code
                
            )
            
            db.add(new_song)
            await db.commit()
            await db.refresh(new_song)
            
            return {
                "success": True,
                "message": "Song uploaded successfully",
                "data": {
                    "song_id": new_song.id,
                    "song_name": new_song.song_name,
                    "artist": new_song.artist,
                    "song_url": new_song.song_url,
                    "thumbnail_url": new_song.thumbnail_url,
                    "hex_code": new_song.hex_code
                }
            }
        
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=400,
                detail=f"Upload failed: {str(e)}"
            )
    


    @staticmethod
    async def list_all_songs(db: AsyncSession) -> dict:
        """Get all songs from database"""
        try:
            result  = await db.execute(select(Song))
            songs = result.scalars().all()
            
            return {
                "success": True,
                "total": len(songs),
                "data": songs
            }
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to fetch songs: {str(e)}"
            )
        





    
    @staticmethod
    async def toggle_favorite(
        song_id: int,
        user_id: str,
        db: AsyncSession
    ) -> dict:
        """Add or remove song from favorites"""
        try:
            # Check if song exists

            result = await db.execute(select(Song).where(Song.id == song_id))
            song_exists = result.scalar_one_or_none()

            if not song_exists:
                raise HTTPException(
                    status_code=404,
                    detail="Song not found"
                )
            



            result = await db.execute(
                 select(Favorite).where(
                     Favorite.song_id == song_id,
                     Favorite.user_id == song_id
                 )
             )  
            
            
            # Check if already favorited
            fav_song = result.scalar_one_or_none()
            



            if fav_song:
                # Remove from favorites
                await db.delete(fav_song)
                await db.commit()
                return {
                    "success": True,
                    "message": "Removed from favorites",
                    "favorited": False
                }
            else:
                # Add to favorites
                new_fav = Favorite(
                    # id=str(uuid.uuid4()),
                    song_id=song_id,
                    user_id=user_id
                )
                db.add(new_fav)
                await db.commit()
                return {
                    "success": True,
                    "message": "Added to favorites",
                    "favorited": True
                }
        
        except HTTPException:
            raise
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=400,
                detail=f"Failed to toggle favorite: {str(e)}"
            )
        


    
    @staticmethod
    async def get_user_favorites(user_id: int, db: AsyncSession) -> dict:
        """Get all favorite songs for a user"""
        try:

            result = await db.execute(
                select(Favorite)
                .where(Favorite.user_id == user_id)
                .options(joinedload(Favorite.song))
            )



            fav_songs = result.unique().scalars().all()
            
            return {
                "success": True,
                "total": len(fav_songs),
                "data": fav_songs
            }
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to fetch favorites: {str(e)}"
            )