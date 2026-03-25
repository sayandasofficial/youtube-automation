from __future__ import annotations

import base64
import os
import pickle
from pathlib import Path

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

from config import settings


SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN_PATH = settings.ROOT_DIR / "token.pickle"
CLIENT_SECRETS_PATH = settings.ROOT_DIR / "client_secrets.json"


def _write_secret_file_from_env(target_path: Path, env_name: str, *, binary: bool = False) -> None:
    env_value = os.getenv(env_name, "").strip()
    if not env_value or target_path.exists():
        return

    target_path.parent.mkdir(parents=True, exist_ok=True)
    if binary:
        target_path.write_bytes(base64.b64decode(env_value))
    else:
        target_path.write_text(env_value, encoding="utf-8")


def _ensure_oauth_files() -> None:
    _write_secret_file_from_env(CLIENT_SECRETS_PATH, "YOUTUBE_CLIENT_SECRETS_JSON")
    _write_secret_file_from_env(TOKEN_PATH, "YOUTUBE_TOKEN", binary=True)


def _load_credentials():
    _ensure_oauth_files()

    credentials = None
    if TOKEN_PATH.exists():
        try:
            with TOKEN_PATH.open("rb") as token_file:
                credentials = pickle.load(token_file)
        except Exception as exc:  # noqa: BLE001
            print(f"YouTube token could not be loaded: {exc}")
            credentials = None

    if credentials and credentials.valid:
        return credentials

    if credentials and credentials.expired and credentials.refresh_token:
        try:
            credentials.refresh(Request())
            with TOKEN_PATH.open("wb") as token_file:
                pickle.dump(credentials, token_file)
            return credentials
        except Exception as exc:  # noqa: BLE001
            print(f"YouTube token refresh failed: {exc}")
            if os.getenv("GITHUB_ACTIONS") == "true":
                print("GitHub Actions will skip upload because token refresh failed.")
                return None

    if os.getenv("GITHUB_ACTIONS") == "true":
        print("token.pickle not found in GitHub Actions. Skipping YouTube upload.")
        return None

    if not CLIENT_SECRETS_PATH.exists():
        raise FileNotFoundError(
            "Missing YouTube OAuth client secrets. Provide client_secrets.json locally "
            "or set YOUTUBE_CLIENT_SECRETS_JSON in the environment."
        )

    flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRETS_PATH), SCOPES)
    credentials = flow.run_local_server(port=0)
    with TOKEN_PATH.open("wb") as token_file:
        pickle.dump(credentials, token_file)
    return credentials


def _build_youtube_service():
    credentials = _load_credentials()
    if credentials is None:
        return None
    return build("youtube", "v3", credentials=credentials)


def upload_video(file_path: str | Path, title: str, hashtags: list[str]) -> bool:
    video_path = Path(file_path)
    if not video_path.exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")

    description = f"Watch till end 👀\n\n{' '.join(hashtags)}"
    tags = [tag.replace("#", "").strip() for tag in hashtags if tag.strip()]

    youtube = _build_youtube_service()
    if youtube is None:
        print("YouTube upload skipped: no usable OAuth token available.")
        return False

    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": tags[:15],
            "categoryId": "24",
        },
        "status": {
            "privacyStatus": "public",
        },
    }

    media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True)
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )

    response = None
    try:
        while response is None:
            status, response = request.next_chunk()
            if status is not None:
                print(f"YouTube upload progress: {int(status.progress() * 100)}%")
        print(f"YouTube upload complete: {response.get('id')}")
        return True
    except HttpError as exc:
        print(f"YouTube upload failed: {exc}")
        return False
    except Exception as exc:  # noqa: BLE001
        print(f"YouTube upload failed: {exc}")
        return False


def upload_short(video_path: Path) -> None:
    _ = video_path
    print("upload step pending title/hashtag data")
