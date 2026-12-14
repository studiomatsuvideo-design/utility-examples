"""Fictional unit tests for generic shingle/Jaccard helpers."""
from __future__ import annotations

import unittest

from shingle_jaccard import jaccard, shingles


class TestShingles(unittest.TestCase):
    def test_empty(self) -> None:
        self.assertEqual(shingles([]), set())

    def test_shorter_than_n(self) -> None:
        self.assertEqual(shingles(["alpha", "beta"], 3), set())

    def test_single_window(self) -> None:
        self.assertEqual(shingles(["alpha", "beta", "gamma"], 3), {"alpha beta gamma"})

    def test_overlapping_windows(self) -> None:
        self.assertEqual(
            shingles(["red", "fox", "jumps", "high"], 3),
            {"red fox jumps", "fox jumps high"},
        )

    def test_custom_n(self) -> None:
        self.assertEqual(shingles(["one", "two", "three"], 2), {"one two", "two three"})


class TestJaccard(unittest.TestCase):
    def test_empty_sets(self) -> None:
        self.assertEqual(jaccard(set(), set()), 0.0)
        self.assertEqual(jaccard({"alpha"}, set()), 0.0)
        self.assertEqual(jaccard(set(), {"alpha"}), 0.0)

    def test_identical(self) -> None:
        self.assertEqual(jaccard({"alpha", "beta"}, {"alpha", "beta"}), 1.0)

    def test_disjoint(self) -> None:
        self.assertEqual(jaccard({"alpha"}, {"beta"}), 0.0)

    def test_partial_overlap(self) -> None:
        self.assertEqual(jaccard({"alpha", "beta"}, {"beta", "gamma"}), 1.0 / 3.0)


if __name__ == "__main__":
    unittest.main()
