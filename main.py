from typing import List

import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import praw

load_dotenv()  # for local dev; harmless on Render

# For Render, we'll configure these as environment variables
reddit = praw.Reddit(
    client_id=os.getenv("REDDIT_CLIENT_ID"),
    client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
    username=os.getenv("REDDIT_USERNAME"),
    password=os.getenv("REDDIT_PASSWORD"),
    user_agent=os.getenv("REDDIT_USER_AGENT", "myapp:v1.0.0 (by u/example)"),
)

app = FastAPI(
    title="Reddit Backend API",
    description="Simple wrapper around Reddit using PRAW",
    version="1.0.0",
)

# Update this to your frontend URL once deployed
ALLOWED_ORIGINS = [
    "http://localhost:3000",         # local web dev
    "http://localhost:8081",         # e.g. React Native dev (Metro)
    "https://your-frontend.app",     # replace with your real domain
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS or ["*"],  # dev: you can use ["*"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/subreddit/{name}")
def get_subreddit_posts(
    name: str,
    limit: int = Query(10, ge=1, le=100),
    sort: str = Query("hot", pattern="^(hot|new|top|rising|controversial)$"),
) -> List[dict]:
    """
    Fetch posts from a subreddit.

    Query params:
      - limit: number of posts (1–100)
      - sort: hot | new | top | rising | controversial
    """

    try:
        subreddit = reddit.subreddit(name)

        if sort == "hot":
            listing = subreddit.hot(limit=limit)
        elif sort == "new":
            listing = subreddit.new(limit=limit)
        elif sort == "top":
            listing = subreddit.top(limit=limit)
        elif sort == "rising":
            listing = subreddit.rising(limit=limit)
        else:  # controversial
            listing = subreddit.controversial(limit=limit)

        posts = []
        for submission in listing:
            posts.append(
                {
                    "id": submission.id,
                    "title": submission.title,
                    "score": submission.score,
                    "url": submission.url,
                    "permalink": f"https://www.reddit.com{submission.permalink}",
                    "num_comments": submission.num_comments,
                    "created_utc": submission.created_utc,
                    "author": submission.author.name if submission.author else None,
                    "selftext": submission.selftext,
                    "subreddit": str(submission.subreddit),
                }
            )

        return posts

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching subreddit: {e}")


@app.get("/")
def root():
    return {"message": "Reddit backend API is running"}
