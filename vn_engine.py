# -*- coding: utf-8 -*-
"""
Bo chuyen chu go Telex "quen bat bo go" -> tieng Viet co dau.

    >>> convert_text("bor vofng owr casi refn ddi nhes")
    'bỏ vòng ở cái rèn đi nhé'

Moi tu duoc "go lai" tung phim nhu UniKey (kieu go tu do: dau co the go sau phu am cuoi,
vd "vietej" -> "việt", "thuongw" -> "thương"). Neu ket qua khong phai la mot am tiet
tieng Viet hop le thi giu nguyen tu goc (de khong pha tu tieng Anh, link, ma code...).
Tu da co chu co dau / ky tu ngoai ASCII thi khong dung toi.
"""

import re

TONE_KEYS = {"s": 1, "f": 2, "r": 3, "x": 4, "j": 5}

TONE_TABLE = {
    "a": "aáàảãạ", "ă": "ăắằẳẵặ", "â": "âấầẩẫậ",
    "e": "eéèẻẽẹ", "ê": "êếềểễệ",
    "i": "iíìỉĩị",
    "o": "oóòỏõọ", "ô": "ôốồổỗộ", "ơ": "ơớờởỡợ",
    "u": "uúùủũụ", "ư": "ưứừửữự",
    "y": "yýỳỷỹỵ",
}

VOWELS = set("aeiouy")
MARKED = set("ăâêôơư")
FINAL_CONS_CHARS = set("cghmnpt")

INITIALS = sorted(["", "b", "c", "ch", "d", "đ", "g", "gh", "gi", "h", "k", "kh", "l", "m", "n",
                   "ng", "ngh", "nh", "p", "ph", "qu", "r", "s", "t", "th", "tr", "v", "x"],
                  key=len, reverse=True)
FINALS = {"", "c", "ch", "m", "n", "ng", "nh", "p", "t"}

# Nguyen am (van) khong duoc co phu am cuoi
NUCLEI_OPEN = {
    "ai", "ao", "au", "ay", "âu", "ây", "eo", "êu", "ia", "iu", "oi", "ôi", "ơi", "ui", "ưi",
    "ưu", "ua", "ưa", "iêu", "yêu", "oai", "oay", "oeo", "uây", "uôi", "uya", "uyu", "ươi", "ươu",
    "uơ",
}
# Nguyen am bat buoc co phu am cuoi
NUCLEI_CLOSED = {"ă", "â", "iê", "yê", "uô", "ươ", "uyê", "oo", "oă", "uâ"}
# Nguyen am co hay khong phu am cuoi deu duoc
NUCLEI_BOTH = {"a", "e", "ê", "i", "o", "ô", "ơ", "u", "ư", "y", "oa", "oe", "uê", "uy"}
NUCLEI = NUCLEI_OPEN | NUCLEI_CLOSED | NUCLEI_BOTH


class _Ch:
    __slots__ = ("base", "mark", "upper", "literal")

    def __init__(self, base, upper, mark="", literal=False):
        self.base = base        # chu cai a-z (thuong)
        self.mark = mark        # '' | '^' (â ê ô) | '(' (ă) | '+' (ơ ư) | '-' (đ)
        self.upper = upper
        self.literal = literal  # da bi "undo" -> khong bien doi nua

    def letter(self):
        b, m = self.base, self.mark
        if m == "^":
            return {"a": "â", "e": "ê", "o": "ô"}.get(b, b)
        if m == "(":
            return "ă" if b == "a" else b
        if m == "+":
            return {"o": "ơ", "u": "ư"}.get(b, b)
        if m == "-":
            return "đ" if b == "d" else b
        return b

    def is_vowel(self):
        return self.base in VOWELS


def _last_cluster(buf):
    """Chi so cac nguyen am cua cum nguyen am cuoi cung (cho phep phu am cuoi phia sau)."""
    i = len(buf) - 1
    while i >= 0 and not buf[i].is_vowel():
        if buf[i].base not in FINAL_CONS_CHARS:
            return []
        i -= 1
    idx = []
    while i >= 0 and buf[i].is_vowel():
        idx.append(i)
        i -= 1
    idx.reverse()
    return idx


def _simulate(word):
    """Go lai tu theo Telex. Tra ve (buf, tone, changed)."""
    buf = []
    tone = 0
    changed = False
    last = None   # hanh dong cuoi: (key, data) de undo khi go lap phim

    for ch in word:
        k = ch.lower()
        up = ch.isupper()
        has_vowel = any(c.is_vowel() for c in buf)

        # ---- dau thanh: s f r x j ----
        if k in TONE_KEYS and has_vowel:
            t = TONE_KEYS[k]
            if last == ("tone", t):
                tone = 0
                buf.append(_Ch(k, up, literal=True))
                last = None
            else:
                tone = t
                changed = True
                last = ("tone", t)
            continue

        # ---- z: xoa dau ----
        if k == "z" and tone:
            tone = 0
            last = None
            continue

        # ---- dd -> đ ----
        if k == "d" and buf:
            p = buf[-1]
            if last == ("dd",) and p.base == "d" and p.mark == "-":
                p.mark = ""
                buf.append(_Ch("d", up, literal=True))
                last = None
                continue
            if p.base == "d" and p.mark == "" and not p.literal:
                p.mark = "-"
                changed = True
                last = ("dd",)
                continue

        # ---- aa ee oo -> â ê ô ----
        if k in ("a", "e", "o"):
            cl = _last_cluster(buf)
            target = None
            for i in reversed(cl):
                if buf[i].base == k and not buf[i].literal:
                    target = i
                    break
            if target is not None:
                c = buf[target]
                if c.mark == "^":
                    if last == ("circ", target):
                        c.mark = ""
                        buf.append(_Ch(k, up, literal=True))
                        last = None
                        continue
                else:
                    c.mark = "^"
                    changed = True
                    last = ("circ", target)
                    continue

        # ---- w -> ă ơ ư / ươ ----
        if k == "w":
            if last and last[0] == "w":
                for i, old in last[1]:
                    buf[i].mark = old
                if last[2]:
                    buf.pop()
                buf.append(_Ch("w", up, literal=True))
                last = None
                continue
            cl = _last_cluster(buf)
            done = []
            # cap u-o -> ươ
            for a, b in zip(cl, cl[1:]):
                if buf[a].base == "u" and buf[b].base == "o" and not buf[a].literal and not buf[b].literal:
                    if not (buf[a].mark == "+" and buf[b].mark == "+"):
                        done = [(a, buf[a].mark), (b, buf[b].mark)]
                        buf[a].mark = "+"
                        buf[b].mark = "+"
                    break
            if not done:
                cand = None
                for i in reversed(cl):          # a / o gan cuoi nhat
                    if buf[i].base in ("a", "o") and not buf[i].literal and buf[i].mark not in ("(", "+"):
                        cand = i
                        break
                if cand is None:
                    for i in cl:                # u dau tien
                        if buf[i].base == "u" and not buf[i].literal and buf[i].mark != "+":
                            cand = i
                            break
                if cand is not None:
                    c = buf[cand]
                    done = [(cand, c.mark)]
                    c.mark = "(" if c.base == "a" else "+"
            if done:
                changed = True
                last = ("w", done, False)
                continue
            # w dung mot minh (sau phu am / dau tu) -> ư
            if not buf or not buf[-1].is_vowel():
                buf.append(_Ch("u", up, mark="+"))
                changed = True
                last = ("w", [], True)
                continue
            buf.append(_Ch("w", up, literal=True))
            last = None
            continue

        buf.append(_Ch(k, up))
        last = None

    return buf, tone, changed


def _fix_uo(letters):
    """ưo -> ươ ; uơ + (chu cai phia sau) -> ươ  (giong UniKey).
    ie / ye + phu am cuoi -> iê / yê (tieng Viet khong co van "ien", "yen" khong mu)."""
    s = list(letters)
    for i in range(len(s) - 2):
        if s[i] in "iy" and s[i + 1] == "e" and s[i + 2] in FINAL_CONS_CHARS:
            s[i + 1] = "ê"
    for i in range(len(s) - 1):
        if s[i] == "ư" and s[i + 1] == "o":
            s[i + 1] = "ơ"
        elif s[i] == "u" and s[i + 1] == "ơ" and i + 2 < len(s) and not (i > 0 and s[i - 1] == "q"):
            s[i] = "ư"
    return s


def _parse(letters):
    """Tach am tiet: (dau, van, cuoi) tren chuoi chu thuong khong dau thanh. None neu khong hop le."""
    word = "".join(letters)
    for ini in INITIALS:
        if not word.startswith(ini):
            continue
        rest = word[len(ini):]
        if ini == "gi" and (not rest or rest[0] not in "aăâeêoôơuưy"):
            # "gi", "gin", "gìn" -> g + i...
            ini, rest = "g", word[1:]
        if ini == "qu" and (not rest or rest[0] in "uư"):
            continue
        j = 0
        while j < len(rest) and rest[j] in "aăâeêioôơuưy":
            j += 1
        nucleus, final = rest[:j], rest[j:]
        if not nucleus or final not in FINALS:
            return None
        if nucleus not in NUCLEI:
            if ini == "qu" and ("u" + nucleus) in NUCLEI:
                pass
            else:
                return None
        if final and nucleus in NUCLEI_OPEN:
            return None
        if not final and nucleus in NUCLEI_CLOSED:
            return None
        if ini in ("k", "gh", "ngh") and nucleus[0] not in "eêiy":
            return None
        return ini, nucleus, final
    return None


def _tone_index(nucleus, final, new_style):
    """Vi tri (trong van) dat dau thanh."""
    n = len(nucleus)
    if n == 1:
        return 0
    if "ươ" in nucleus:
        return nucleus.index("ơ")
    marked = [i for i, c in enumerate(nucleus) if c in MARKED]
    if marked:
        return marked[-1]
    if final:
        return n - 1
    if n == 3:
        return 1
    if nucleus in ("oa", "oe", "uy"):
        return 1 if new_style else 0
    return 0


def convert_word(word, new_style=False):
    """Chuyen 1 tu (chi gom chu a-z). Tra ve tu goc neu khong chuyen duoc."""
    if not word or not word.isascii() or not word.isalpha():
        return word
    buf, tone, changed = _simulate(word)
    if not changed:
        return word
    letters = _fix_uo([c.letter() for c in buf])
    uppers = [c.upper for c in buf]
    parsed = _parse(letters)
    if not parsed:
        return word
    ini, nucleus, final = parsed
    if final in ("c", "ch", "p", "t") and tone not in (0, 1, 5):
        return word
    if tone:
        pos = len(ini) + _tone_index(nucleus, final, new_style)
        letters[pos] = TONE_TABLE[letters[pos]][tone]
    out = "".join(l.upper() if u else l for l, u in zip(letters, uppers))
    return out


_WORD_RE = re.compile(r"[A-Za-z]+")
_TOKEN_RE = re.compile(r"\S+")


def convert_text(text, new_style=False, exceptions=None):
    """Chuyen ca doan van ban. exceptions: tap cac tu (chu thuong) giu nguyen."""
    exc = {e.strip().lower() for e in (exceptions or []) if e.strip()}

    def fix_token(m):
        tok = m.group(0)
        # bo qua link, email, duong dan, tu da co dau
        if not tok.isascii() or "://" in tok or "@" in tok or "\\" in tok or tok.startswith("www."):
            return tok
        return _WORD_RE.sub(lambda w: w.group(0) if w.group(0).lower() in exc
                            else convert_word(w.group(0), new_style), tok)

    return _TOKEN_RE.sub(fix_token, text)


if __name__ == "__main__":
    import sys
    src = " ".join(sys.argv[1:]) or "bor vofng trogn owr casi refn ddi nhes"
    print(convert_text(src))
