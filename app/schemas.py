from pydantic import BaseModel
from typing import Optional


class CreateTweetRequest(BaseModel):
    tweet_data: str
    tweet_media_ids: Optional[list[int]] = None


class CreateTweetResponse(BaseModel):
    result: bool
    tweet_id: int


class UploadMediaResponse(BaseModel):
    result: bool
    media_id: int
