import tempfile
import unittest
from pathlib import Path

import pandas as pd

from database import TweetDatabase


def tweet_frame(text, likes):
    return pd.DataFrame(
        {
            "id": [42],
            "text": [text],
            "created_at": [pd.Timestamp("2026-07-18T08:00:00Z")],
            "author_id": [7],
            "author_name": ["Example"],
            "author_username": ["example"],
            "retweet_count": [1],
            "like_count": [likes],
            "reply_count": [2],
            "language": ["en"],
            "sentiment_compound": [0.5],
            "sentiment_positive": [0.6],
            "sentiment_negative": [0.1],
            "sentiment_neutral": [0.3],
            "sentiment_label": ["Positive"],
        }
    )


class TweetDatabaseTests(unittest.TestCase):
    def test_repeated_tweet_id_updates_instead_of_failing(self):
        with tempfile.TemporaryDirectory() as directory:
            database = TweetDatabase(str(Path(directory) / "tweets.db"))
            try:
                self.assertEqual(database.save_tweets(tweet_frame("First", 3), "first"), 1)
                self.assertEqual(database.save_tweets(tweet_frame("Updated", 9), "second"), 1)

                rows = database.get_all_tweets()
            finally:
                database.close()

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows.loc[0, "text"], "Updated")
        self.assertEqual(rows.loc[0, "like_count"], 9)
        self.assertEqual(rows.loc[0, "search_query"], "second")


if __name__ == "__main__":
    unittest.main()
