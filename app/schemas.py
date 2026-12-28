from pydantic import BaseModel


class CreateTweetRequest(BaseModel):
    tweet_data: str
    tweet_media_ids: list[int] | None = None


class CreateTweetResponse(BaseModel):
    result: bool
    tweet_id: int


class UploadMediaResponse(BaseModel):
    result: bool
    media_id: int
