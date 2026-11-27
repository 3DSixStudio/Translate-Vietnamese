# -*- coding: utf-8 -*-
"""Chay: python -m unittest discover tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vn_engine import convert_text, convert_word  # noqa: E402

CASES = {
    "bor vofng trong owr casi refn ddi nhes": "bỏ vòng trong ở cái rèn đi nhé",
    "Tieengs Vieetj": "Tiếng Việt",
    "tiengs vietej": "tiếng việt",
    "nguwowif": "người", "nguwoif": "người", "nguoiwf": "người",
    "dduowcj": "được", "dduocwj": "được",
    "thuongw": "thương", "thuwowng": "thương",
    "muwa": "mưa", "tuwj": "tự", "nhw": "như", "w": "ư",
    "hoaf": "hòa", "khoer": "khỏe", "thuyr": "thủy",
    "quys": "quý", "quoocs": "quốc", "gif": "gì", "giuwx": "giữ", "gieets": "giết",
    "chuyeenr": "chuyển", "khuya": "khuya", "chuyeenj": "chuyện", "yeeu": "yêu", "nuwowcs": "nước",
    "DDaay": "Đây", "VIEETJ NAM": "VIỆT NAM", "Haf Nooij": "Hà Nội",
    "trawng": "trăng", "awn": "ăn", "caan": "cân", "xooong": "xoong", "xoong": "xông",
    "casi": "cái", "baof": "bào", "ddaauf": "đầu", "dauaf": "dầu",
    "hoir": "hỏi", "ngax": "ngã", "nawngj": "nặng",
    "class": "class", "hello": "hello", "google.com": "google.com",
    "https://abc.com/ddi": "https://abc.com/ddi",
    "đã có dấu": "đã có dấu",
    "ass": "ass", "baoo": "baoo", "aww": "aww", "trawwng": "trawwng",
    "chafo banj, minhf laf": "chào bạn, mình là",
    "toio ddang gox tieengs vieetj": "tôi đang gõ tiếng việt",
    "khoong bieets": "không biết",
    "cuar soor": "của sổ", "cuwar": "cửa", "tiengs": "tiếng",
}


class EngineTest(unittest.TestCase):
    def test_cases(self):
        bad = []
        for src, want in CASES.items():
            got = convert_text(src)
            if got != want:
                bad.append(f"{src!r}: got {got!r} want {want!r}")
        self.assertFalse(bad, "\n" + "\n".join(bad))

    def test_new_style(self):
        self.assertEqual(convert_word("hoaf", new_style=True), "hoà")
        self.assertEqual(convert_word("thuyr", new_style=True), "thuỷ")
        self.assertEqual(convert_word("toans", new_style=True), "toán")

    def test_exceptions(self):
        self.assertEqual(convert_text("this is ok", exceptions=["this", "is"]), "this is ok")


if __name__ == "__main__":
    unittest.main()
