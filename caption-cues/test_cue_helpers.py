import unittest

import vpj_mora_timing as m


class TestCueHelpersFictional(unittest.TestCase):
    def test_chunk_text_for_cues_sample(self):
        self.assertEqual(m.chunk_text_for_cues("あ。い！"), ["あ。", "い！"])

    def test_cues_for_spans_sample(self):
        self.assertEqual(
            m.cues_for_spans("あ。い！", [(0, 0.2), (0.2, 0.5)]),
            [
                {"text": "あ。", "start_sec": 0, "end_sec": 0.2},
                {"text": "い！", "start_sec": 0.2, "end_sec": 0.5},
            ],
        )

    def test_chunk_text_for_cues_empty(self):
        self.assertEqual(m.chunk_text_for_cues(""), [])

    def test_cues_for_spans_empty_text(self):
        self.assertEqual(m.cues_for_spans("", [(0, 0.2)]), [])

    def test_cues_for_spans_empty_span(self):
        self.assertEqual(m.cues_for_spans("あ。い！", []), [])

    def test_cues_for_spans_rounding(self):
        self.assertEqual(
            m.cues_for_spans("あ。", [(0.1234, 0.5678)]),
            [{"text": "あ。", "start_sec": 0.123, "end_sec": 0.568}],
        )


if __name__ == "__main__":
    unittest.main()
