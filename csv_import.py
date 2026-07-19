"""
CSV import helpers for tweet-like exports.
"""

import hashlib
from datetime import datetime

import pandas as pd


TWEET_COLUMNS = [
    "id",
    "text",
    "created_at",
    "author_id",
    "author_name",
    "author_username",
    "retweet_count",
    "like_count",
    "reply_count",
    "language",
]


COLUMN_ALIASES = {
    "id": ("id", "tweet_id", "post_id", "status_id"),
    "text": (
        "text",
        "tweet",
        "tweet text",
        "tweet_text",
        "full_text",
        "content",
        "body",
    ),
    "created_at": ("created_at", "date", "timestamp", "time", "published_at"),
    "author_id": ("author_id", "user_id", "account_id"),
    "author_name": ("author_name", "name", "display_name"),
    "author_username": (
        "author_username",
        "username",
        "screen_name",
        "handle",
        "user",
    ),
    "retweet_count": ("retweet_count", "retweets", "reposts", "share_count"),
    "like_count": ("like_count", "likes", "favorite_count", "favorites"),
    "reply_count": ("reply_count", "replies", "comments", "comment_count"),
    "language": ("language", "lang", "locale"),
}


def normalize_tweet_csv(file_obj):
    """
    Read a CSV file object and normalize it to the dashboard tweet schema.
    """
    raw_df = pd.read_csv(file_obj)
    return normalize_tweet_dataframe(raw_df)


def normalize_tweet_dataframe(raw_df):
    """
    Normalize common tweet export columns to the app's expected dataframe shape.
    """
    if raw_df.empty:
        return pd.DataFrame(columns=TWEET_COLUMNS)

    df = raw_df.rename(columns={column: str(column).strip().lower() for column in raw_df.columns})
    column_map = _build_column_map(df.columns)

    text_column = column_map.get("text")
    if text_column is None:
        raise ValueError("CSV must include a tweet text column.")

    normalized = pd.DataFrame()
    normalized["text"] = df[text_column].fillna("").astype(str).str.strip()
    normalized = normalized[normalized["text"] != ""].copy()

    if normalized.empty:
        return pd.DataFrame(columns=TWEET_COLUMNS)

    normalized["id"] = _id_column(
        df,
        column_map.get("id"),
        normalized.index,
        column_map,
    )
    normalized["created_at"] = _datetime_column(df, column_map.get("created_at"), normalized.index)
    normalized["author_id"] = _number_column(df, column_map.get("author_id"), normalized.index)
    normalized["author_name"] = _text_column(df, column_map.get("author_name"), normalized.index, "Unknown")
    normalized["author_username"] = _username_column(
        df,
        column_map.get("author_username"),
        normalized.index,
    )
    normalized["retweet_count"] = _number_column(df, column_map.get("retweet_count"), normalized.index)
    normalized["like_count"] = _number_column(df, column_map.get("like_count"), normalized.index)
    normalized["reply_count"] = _number_column(df, column_map.get("reply_count"), normalized.index)
    normalized["language"] = _text_column(df, column_map.get("language"), normalized.index, "")

    return normalized[TWEET_COLUMNS].reset_index(drop=True)


def _build_column_map(columns):
    normalized_columns = {str(column).strip().lower(): column for column in columns}
    column_map = {}

    for target, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in normalized_columns:
                column_map[target] = normalized_columns[alias]
                break

    return column_map


def _text_column(df, column, index, default):
    if column is None:
        return pd.Series([default] * len(index), index=index)

    return df.loc[index, column].fillna(default).astype(str)


def _username_column(df, column, index):
    usernames = _text_column(df, column, index, "Unknown")
    return usernames.str.removeprefix("@").replace("", "Unknown")


def _number_column(df, column, index):
    if column is None:
        return pd.Series([0] * len(index), index=index, dtype="int64")

    numbers = pd.to_numeric(df.loc[index, column], errors="coerce")
    return numbers.fillna(0).astype("int64")


def _id_column(df, column, index, column_map):
    if column is None:
        numbers = pd.Series(index=index, dtype="float64")
    else:
        numbers = pd.to_numeric(df.loc[index, column], errors="coerce")

    fallback = pd.Series(
        (
            _stable_row_id(df.loc[row_index], column_map)
            for row_index in index
        ),
        index=index,
        dtype="int64",
    )
    return numbers.fillna(fallback).astype("int64")


def _stable_row_id(row, column_map):
    identity_columns = [
        column_map.get(name)
        for name in ("text", "created_at", "author_username", "author_id")
        if column_map.get(name) is not None
    ]
    payload = "\x1f".join(
        "" if pd.isna(row[column]) else str(row[column])
        for column in identity_columns
    )
    digest = hashlib.sha256(payload.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big") & ((1 << 63) - 1)


def _datetime_column(df, column, index):
    if column is None:
        return pd.Series([datetime.now()] * len(index), index=index)

    dates = pd.to_datetime(df.loc[index, column], errors="coerce")
    return dates.fillna(datetime.now())
