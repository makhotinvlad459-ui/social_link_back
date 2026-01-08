from sqlalchemy import Column, Integer, String, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class User(BaseModel):
    __tablename__= "users"

    name = Column(String(100), nullable=False)
    api_key = Column(String(100), unique=True, index=True, nullable=False)
    bio = Column(Text, nullable=True)

    tweets = relationship("Tweet",back_populates="author",
                          lazy="dynamic")
    likes = relationship('Like', back_populates= "user",
                         lazy="select")
    followers = relationship("Follower", back_populates="following",
                             foreign_keys="Follower.following_id",lazy="select")
    following = relationship("Follower", back_populates='follower',
                             foreign_keys="Follower.follower_id",lazy="select")


class Tweet(BaseModel):
    __tablename__ = "tweets"

    content = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"),
                       nullable=False)

    author = relationship("User", back_populates="tweets")
    likes = relationship("Like", back_populates="tweet",
                         )
    tweet_media = relationship("TweetMedia", back_populates="tweet",
                               cascade="all, delete-orphan")


class Like(BaseModel):
    __tablename__ = "likes"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                     nullable=False)
    tweet_id = Column(Integer, ForeignKey("tweets.id", ondelete="CASCADE"),
                      nullable=False)

    __table_args__ = (UniqueConstraint('user_id', 'tweet_id',
                                       name='unique_user_tweet_like'),)

    user = relationship("User", back_populates="likes")
    tweet = relationship("Tweet", back_populates="likes")


class Media(BaseModel):
    __tablename__ = "media"

    filename = Column(String(255), nullable=False)
    filepath = Column(Text, nullable=False)
    mime_type = Column(String(100), nullable=False)
    size = Column(Integer, nullable=False)

    tweet_media = relationship("TweetMedia", back_populates="media")


class TweetMedia(BaseModel):
    __tablename__ = "tweet_media"

    tweet_id = Column(Integer, ForeignKey("tweets.id", ondelete="CASCADE"),
                      nullable=False)
    media_id = Column(Integer, ForeignKey("media.id", ondelete="CASCADE"),
                      nullable=False)

    tweet = relationship("Tweet", back_populates="tweet_media")
    media = relationship("Media", back_populates="tweet_media")


class Follower(BaseModel):
    __tablename__ = "followers"

    follower_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                         nullable=False)
    following_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                          nullable=False)

    __table_args__ = (UniqueConstraint('follower_id', 'following_id',
                                       name='unique_follower_following'),)

    follower = relationship("User", foreign_keys=[follower_id],
                            back_populates="following")
    following = relationship("User", foreign_keys=[following_id],
                             back_populates="followers")