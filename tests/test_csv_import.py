import unittest

import pandas as pd

from csv_import import normalize_tweet_dataframe


class CsvImportTests(unittest.TestCase):
    def test_missing_metrics_default_to_zero(self):
        result = normalize_tweet_dataframe(
            pd.DataFrame(
                {
                    "Tweet Text": ["First post", "Second post"],
                    "Username": ["@first", "@second"],
                }
            )
        )

        self.assertEqual(result["text"].tolist(), ["First post", "Second post"])
        self.assertEqual(result["author_username"].tolist(), ["first", "second"])
        self.assertEqual(result["retweet_count"].tolist(), [0, 0])
        self.assertEqual(result["like_count"].tolist(), [0, 0])
        self.assertEqual(result["reply_count"].tolist(), [0, 0])
        self.assertEqual(result["author_id"].tolist(), [0, 0])
        self.assertEqual(len(set(result["id"].tolist())), 2)

    def test_generated_ids_are_stable(self):
        source = pd.DataFrame({"content": ["Stable post"], "likes": [4]})

        first = normalize_tweet_dataframe(source)
        changed_metrics = source.copy()
        changed_metrics["likes"] = 9
        second = normalize_tweet_dataframe(changed_metrics)

        self.assertEqual(first["id"].tolist(), second["id"].tolist())
        self.assertEqual(first["like_count"].tolist(), [4])
        self.assertEqual(second["like_count"].tolist(), [9])

    def test_explicit_ids_and_metrics_are_preserved(self):
        result = normalize_tweet_dataframe(
            pd.DataFrame(
                {
                    "tweet_id": ["123"],
                    "full_text": ["Mapped post"],
                    "retweets": ["5"],
                    "favorites": ["8"],
                    "comments": ["2"],
                }
            )
        )

        self.assertEqual(result["id"].tolist(), [123])
        self.assertEqual(result["retweet_count"].tolist(), [5])
        self.assertEqual(result["like_count"].tolist(), [8])
        self.assertEqual(result["reply_count"].tolist(), [2])


if __name__ == "__main__":
    unittest.main()
