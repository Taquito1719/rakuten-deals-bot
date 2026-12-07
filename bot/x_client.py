"""X(旧Twitter)へ投稿する。OAuth 1.0a のユーザー認証(期限切れしないので常駐ボット向き)。"""
import os

import requests
from requests_oauthlib import OAuth1

POST_URL = "https://api.x.com/2/tweets"


def post(text):
    auth = OAuth1(
        os.environ["X_API_KEY"],
        os.environ["X_API_SECRET"],
        os.environ["X_ACCESS_TOKEN"],
        os.environ["X_ACCESS_SECRET"],
    )
    res = requests.post(POST_URL, json={"text": text}, auth=auth, timeout=20)
    if res.status_code >= 300:
        raise RuntimeError(f"X API {res.status_code}: {res.text[:300]}")
    return res.json()["data"]["id"]
