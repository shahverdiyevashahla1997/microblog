import os
import uuid

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app import services, schemas
from app.models import User

router = APIRouter()
root_router = APIRouter()


# ------------------------------------------------------------------ tweets

@router.post("/tweets", response_model=schemas.CreateTweetResponse)
def create_tweet(
    payload: schemas.CreateTweetRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tweet = services.create_tweet(
        db, payload.tweet_data, user.id, payload.tweet_media_ids or []
    )
    return {"result": True, "tweet_id": tweet.id}


@router.delete("/tweets/{tweet_id}")
def delete_tweet(
    tweet_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        services.delete_tweet(db, tweet_id, user.id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"result": False, "error_type": "NotFoundError", "error_message": "Tweet not found"},
        )
    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"result": False, "error_type": "PermissionError", "error_message": "You can only delete your own tweets"},
        )
    return {"result": True}


@router.get("/tweets")
def get_tweets_feed(
    offset: int = Query(0, ge=0),
    limit: int | None = Query(None, ge=1),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    feed = services.get_feed(db, user.id, offset=offset, limit=limit)
    return {"result": True, "tweets": feed["tweets"], "allTweetsCount": feed["allTweetsCount"]}


@root_router.patch("/tweets")
def edit_tweet(
    payload: dict,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tweet_id = payload.get("id")
    content = payload.get("tweet_data") or payload.get("content", "")
    if not tweet_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"result": False, "error_type": "ValidationError", "error_message": "Tweet id is required"},
        )
    try:
        tweet = services.edit_tweet(db, int(tweet_id), content, user.id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"result": False, "error_type": "NotFoundError", "error_message": "Tweet not found"},
        )
    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"result": False, "error_type": "PermissionError", "error_message": "You can only edit your own tweets"},
        )
    return {"result": True, "tweet_id": tweet.id}


# ------------------------------------------------------------------ likes

@router.post("/tweets/{tweet_id}/likes")
def like_tweet(
    tweet_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        services.like_tweet(db, tweet_id, user.id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"result": False, "error_type": "NotFoundError", "error_message": "Tweet not found"},
        )
    return {"result": True}


@router.delete("/tweets/{tweet_id}/likes")
def unlike_tweet(
    tweet_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        services.unlike_tweet(db, tweet_id, user.id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"result": False, "error_type": "NotFoundError", "error_message": "Tweet not found"},
        )
    return {"result": True}


# ------------------------------------------------------------------ follows

@router.post("/users/{user_id}/follow")
def follow_user(
    user_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        services.follow_user(db, user.id, user_id)
    except ValueError as e:
        error_message = str(e)
        if error_message == "Cannot follow yourself":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"result": False, "error_type": "ValidationError", "error_message": error_message},
            )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"result": False, "error_type": "NotFoundError", "error_message": error_message},
        )
    return {"result": True}


@router.delete("/users/{user_id}/follow")
def unfollow_user(
    user_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    services.unfollow_user(db, user.id, user_id)
    return {"result": True}


# ------------------------------------------------------------------ users

@router.get("/users/me")
def get_my_profile(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = services.get_user_profile(db, user.id)
    return {"result": True, "user": profile}


@router.get("/users/{user_id}")
def get_user_profile(
    user_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        profile = services.get_user_profile(db, user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"result": False, "error_type": "NotFoundError", "error_message": "User not found"},
        )
    return {"result": True, "user": profile}


# PUT /me — фронтенд зовёт БЕЗ /api
@root_router.put("/me")
def edit_profile(
    payload: dict,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        profile = services.edit_profile(db, user.id, payload)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"result": False, "error_type": "NotFoundError", "error_message": "User not found"},
        )
    return {"result": True, "user": profile}


# ------------------------------------------------------------------ medias

@router.post("/medias", response_model=schemas.UploadMediaResponse)
def upload_media(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ext = os.path.splitext(file.filename)[1] or ".png"
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join("uploads", filename)

    with open(filepath, "wb") as f:
        content = file.file.read()
        f.write(content)

    media = services.save_media(db, filepath, file.content_type or "image/png")
    return {"result": True, "media_id": media.id}
