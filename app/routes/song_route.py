from fastapi import APIRouter, Depends,File, Form, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.middleware.auth_middleware import auth_middleware
from app.service.song_service import SongService

from ..pydanticschemas.favorite_song import FavoriteSong

router = APIRouter(prefix="/songs", tags=["songs"])


# http://localhost:8000/api/songs/upload
# {
#   x-auth-token
#   token_id

# }
@router.post('/upload', status_code=201)
async def upload_song(
      song_url: UploadFile = File(...),
      thumbnail_url: UploadFile = File(...),
      artist: str = Form(...),
      song_name: str = Form(...),
      hex_code: str = Form(...),
     db: Session = Depends(get_db),
     auth_dict=Depends(auth_middleware)
):
      """
      Upload a new song with thumbnail
    - **song**: Audio file (mp3, wav, m4a, etc.)
    - **thumbnail**: Cover art image
    - **artist**: Artist name
    - **song_name**: Name of the song
    - **hex_code**: Color code (hex format)

      """
      return await SongService.upload_song(
            song_url=song_url,
            thumbnail_url=thumbnail_url,
            artist=artist,
            song_name=song_name,
            hex_code=hex_code,
            db=db
      )



@router.get('/list')
async def list_songs(
      db: Session = Depends(get_db),
      auth_details=Depends(auth_middleware)

):
      """
      Get all available songs
      """
      return await SongService.list_all_songs(db=db)




# http://localhost:8000/api/songs/favorite
# {
#     "song_id": 1
# }
      
@router.post('/favorite')
async def toggle_favorite(
      song: FavoriteSong,
      db: AsyncSession = Depends(get_db),
      auth_details=Depends(auth_middleware)
): 
      """
      Add or remove a song from user's favorites
    - **song_id**: ID of the song to favorite/unfavorite
      """

      user_id = auth_details['uid']

      return await SongService.toggle_favorite(
            song_id=song.song_id,
            user_id=user_id,
            db=db
      )




# http://localhost:8000/api/songs/list/favorites
@router.get('/list/favorites')
async def list_favorite_songs(
      db: AsyncSession = Depends(get_db),
      auth_details=Depends(auth_middleware)
):
      """
      Get user's favorite songs
      """

      user_id = auth_details["uid"]
      return await SongService.get_user_favorites(
            user_id=user_id,
            db=db
      )
