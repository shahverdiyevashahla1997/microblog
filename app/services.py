import os
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app import models

BASE_MEDIA_DIR = "uploads"
os.makedirs(BASE_MEDIA_DIR, exist_ok=True)

DEFAULT_PIC = "https://i.pravatar.cc/300?u=default"
DEFAULT_COVER = "https://picsum.photos/seed/cover{}/1500/500"


# ------------------------------------------------------------------ seeding


def seed_data(db: Session) -> None:
    if db.query(models.User).count() > 0:
        return

    alice = models.User(
        username="Alice",
        nickname="@alice",
        api_key="test",
        description="Frontend developer. Coffee enthusiast.",
        website="https://alice.dev",
        pic="https://i.pravatar.cc/300?u=alice",
        pic_cover="https://picsum.photos/seed/cover1/1500/500",
    )
    bob = models.User(
        username="Bob",
        nickname="@bob",
        api_key="test2",
        description="Backend engineer. Python lover.",
        website="https://bob.dev",
        pic="https://i.pravatar.cc/300?u=bob",
        pic_cover="https://picsum.photos/seed/cover2/1500/500",
    )
    charlie = models.User(
        username="Charlie",
        nickname="@charlie",
        api_key="test3",
        description="DevOps wizard. Kubernetes chef.",
        website="https://charlie.dev",
        pic="https://i.pravatar.cc/300?u=charlie",
        pic_cover="https://picsum.photos/seed/cover3/1500/500",
    )
    diana = models.User(
        username="Diana",
        nickname="@diana",
        api_key="test4",
        description="UX designer. Creative mind.",
        website="https://diana.design",
        pic="https://i.pravatar.cc/300?u=diana",
        pic_cover="https://picsum.photos/seed/cover4/1500/500",
    )
    db.add_all([alice, bob, charlie, diana])
    db.commit()

    db.add_all(
        [
            models.Follow(follower_id=bob.id, followed_id=alice.id),
            models.Follow(follower_id=charlie.id, followed_id=alice.id),
            models.Follow(follower_id=alice.id, followed_id=diana.id),
        ]
    )
    db.commit()

    t1 = models.Tweet(content="Hello! This is Alice first tweet.", author_id=alice.id)
    t2 = models.Tweet(content="Second tweet just in case.", author_id=alice.id)
    t3 = models.Tweet(content="Diana writes a tweet!", author_id=diana.id)
    db.add_all([t1, t2, t3])
    db.commit()

    db.add_all(
        [
            models.Like(user_id=charlie.id, tweet_id=t1.id),
            models.Like(user_id=diana.id, tweet_id=t1.id),
            models.Like(user_id=bob.id, tweet_id=t2.id),
        ]
    )
    db.commit()

    print("Database seeded with test data.")


# ------------------------------------------------------------------ tweets


def create_tweet(
    db: Session, content: str, author_id: int, media_ids: list[int]
) -> models.Tweet:
    tweet = models.Tweet(content=content, author_id=author_id)
    db.add(tweet)
    db.commit()
    db.refresh(tweet)

    for mid in media_ids:
        media = db.query(models.Media).filter(models.Media.id == mid).first()
        if media:
            media.tweet_id = tweet.id
    db.commit()
    db.refresh(tweet)
    return tweet


def delete_tweet(db: Session, tweet_id: int, user_id: int) -> bool:
    tweet = db.query(models.Tweet).filter(models.Tweet.id == tweet_id).first()
    if not tweet:
        raise ValueError("Tweet not found")
    if tweet.author_id != user_id:
        raise PermissionError("Cannot delete another user's tweet")
    db.delete(tweet)
    db.commit()
    return True


def edit_tweet(db: Session, tweet_id: int, content: str, user_id: int) -> models.Tweet:
    tweet = db.query(models.Tweet).filter(models.Tweet.id == tweet_id).first()
    if not tweet:
        raise ValueError("Tweet not found")
    if tweet.author_id != user_id:
        raise PermissionError("Cannot edit another user's tweet")
    tweet.content = content
    db.commit()
    db.refresh(tweet)
    return tweet


# ------------------------------------------------------------------ likes


def like_tweet(db: Session, tweet_id: int, user_id: int) -> bool:
    tweet = db.query(models.Tweet).filter(models.Tweet.id == tweet_id).first()
    if not tweet:
        raise ValueError("Tweet not found")

    existing = (
        db.query(models.Like)
        .filter(models.Like.user_id == user_id, models.Like.tweet_id == tweet_id)
        .first()
    )
    if existing:
        return True

    db.add(models.Like(user_id=user_id, tweet_id=tweet_id))
    db.commit()
    return True


def unlike_tweet(db: Session, tweet_id: int, user_id: int) -> bool:
    tweet = db.query(models.Tweet).filter(models.Tweet.id == tweet_id).first()
    if not tweet:
        raise ValueError("Tweet not found")

    like = (
        db.query(models.Like)
        .filter(models.Like.user_id == user_id, models.Like.tweet_id == tweet_id)
        .first()
    )
    if not like:
        return True

    db.delete(like)
    db.commit()
    return True


# ------------------------------------------------------------------ follows


def follow_user(db: Session, follower_id: int, followed_id: int) -> bool:
    if follower_id == followed_id:
        raise ValueError("Cannot follow yourself")

    followed = db.query(models.User).filter(models.User.id == followed_id).first()
    if not followed:
        raise ValueError("User not found")

    existing = (
        db.query(models.Follow)
        .filter(
            models.Follow.follower_id == follower_id,
            models.Follow.followed_id == followed_id,
        )
        .first()
    )
    if existing:
        return True

    db.add(models.Follow(follower_id=follower_id, followed_id=followed_id))
    db.commit()
    return True


def unfollow_user(db: Session, follower_id: int, followed_id: int) -> bool:
    existing = (
        db.query(models.Follow)
        .filter(
            models.Follow.follower_id == follower_id,
            models.Follow.followed_id == followed_id,
        )
        .first()
    )
    if not existing:
        return True

    db.delete(existing)
    db.commit()
    return True


# ------------------------------------------------------------------ feed


def get_feed(
    db: Session, user_id: int, offset: int = 0, limit: int | None = None
) -> dict:
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise ValueError("User not found")

    following_ids = [f.followed_id for f in user.following]
    if not following_ids:
        return {"tweets": [], "allTweetsCount": 0}

    all_tweets_count = (
        db.query(models.Tweet).filter(models.Tweet.author_id.in_(following_ids)).count()
    )

    query = db.query(models.Tweet).filter(models.Tweet.author_id.in_(following_ids))

    if limit is not None:
        query = query.offset(offset).limit(limit)
    elif offset > 0:
        query = query.offset(offset)

    tweets = query.all()

    tweets.sort(key=lambda t: (len(t.likes), t.created_at), reverse=True)

    result: list[dict] = []
    for t in tweets:
        likes_list = [
            {"user_id": like.user.id, "name": like.user.username} for like in t.likes
        ]
        attachments = [f"/{m.path}" for m in t.attachments]
        result.append(
            {
                "id": t.id,
                "content": t.content,
                "stamp": t.created_at.isoformat()
                if t.created_at
                else datetime.now(UTC).isoformat(),
                "attachments": attachments,
                "author": {"id": t.author.id, "name": t.author.username},
                "likes": likes_list,
            }
        )
    return {"tweets": result, "allTweetsCount": all_tweets_count}


# ------------------------------------------------------------------ profile


def get_user_profile(db: Session, user_id: int) -> dict:
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise ValueError("User not found")

    followers_list = [
        {"id": f.follower.id, "name": f.follower.username} for f in user.followers
    ]
    following_list = [
        {"id": f.followed.id, "name": f.followed.username} for f in user.following
    ]

    return {
        "id": user.id,
        "name": user.username,
        "profile": {
            "name": user.username,
            "description": user.description or "",
            "website": user.website or "",
            "pic": user.pic or DEFAULT_PIC,
            "pic_cover": user.pic_cover or DEFAULT_COVER.format(user.id),
        },
        "createdAt": user.created_at.isoformat() if user.created_at else None,
        "followers": followers_list,
        "following": following_list,
    }


def edit_profile(db: Session, user_id: int, profile_data: dict) -> dict:
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise ValueError("User not found")

    if "name" in profile_data:
        user.username = profile_data["name"]
    if "description" in profile_data:
        user.description = profile_data["description"]
    if "website" in profile_data:
        user.website = profile_data["website"]
    if "pic" in profile_data:
        user.pic = profile_data["pic"]
    if "pic_cover" in profile_data:
        user.pic_cover = profile_data["pic_cover"]

    db.commit()
    db.refresh(user)
    return get_user_profile(db, user.id)


# ------------------------------------------------------------------ media


def save_media(
    db: Session, file_path: str, mime_type: str = "image/png"
) -> models.Media:
    filename = os.path.basename(file_path)
    media = models.Media(
        filename=filename,
        path=file_path,
        mime_type=mime_type,
        tweet_id=None,
    )
    db.add(media)
    db.commit()
    db.refresh(media)
    return media
