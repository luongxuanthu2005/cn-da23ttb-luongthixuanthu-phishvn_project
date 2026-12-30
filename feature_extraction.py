"""Trích xuất 20 đặc trưng PhishVN, không truy cập địa chỉ URL."""
import ipaddress
import math
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd
import tldextract

BASE_DIR = Path(__file__).resolve().parent
FEATURES = [
    "url_len", "dom_len", "tld_len", "subdom_cnt", "path_len", "query_len",
    "letter_cnt", "digit_cnt", "special_cnt", "eq_cnt", "qm_cnt", "amp_cnt",
    "dot_cnt", "dash_cnt", "under_cnt", "slash_cnt",
    "letter_ratio", "digit_ratio", "spec_ratio", "entropy",
]
# Danh sách hậu tố tham chiếu được tái tạo từ cột tld của PhishVN,
# để thống nhất với quy ước của bảng đặc trưng gốc.
KNOWN_SUFFIXES = frozenset(
    (BASE_DIR / "data/phishvn_suffixes.txt").read_text(encoding="utf-8").splitlines()
)
# Dùng snapshot có sẵn trong thư viện (không tải PSL, không truy cập Internet).
OFFLINE_TLD = tldextract.TLDExtract(
    suffix_list_urls=(), cache_dir=None, include_psl_private_domains=False
)


def normalize_url(url: str):
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Vui lòng nhập URL.")
    url = url.strip()
    if len(url) > 8192 or any(c.isspace() or ord(c) < 32 for c in url):
        raise ValueError("URL quá dài hoặc chứa khoảng trắng/ký tự điều khiển.")
    if not re.match(r"(?i)^https?://", url):
        if "://" in url:
            raise ValueError("Chỉ hỗ trợ URL HTTP/HTTPS.")
        url = "http://" + url
    try:
        parsed = urlsplit(url)
        host = parsed.hostname
        _ = parsed.port
    except ValueError as e:
        raise ValueError("Cấu trúc URL hoặc cổng không hợp lệ.") from e
    if not host or "." not in host or parsed.password is not None:
        raise ValueError("Hãy nhập một tên miền hợp lệ (không chứa mật khẩu).")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        raise ValueError("Mô hình này chỉ hỗ trợ URL tên miền, không hỗ trợ địa chỉ IP.")
    host = host.rstrip(".")
    if len(host) > 253 or any(
        not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", part, re.I)
        for part in host.split(".")
    ):
        raise ValueError("Tên miền phải dùng định dạng ASCII/Punycode hợp lệ.")
    return url, parsed, host


def domain_parts(host: str):
    parts = host.split(".")
    # Ưu tiên hậu tố khớp dài nhất theo dữ liệu PhishVN.
    suffix = next(
        (".".join(parts[i:]) for i in range(len(parts))
         if ".".join(parts[i:]) in KNOWN_SUFFIXES),
        "",
    )
    if not suffix:
        suffix = OFFLINE_TLD(host).suffix
    if suffix:
        num_suffix = len(suffix.split("."))
        domain = ".".join(parts[-num_suffix - 1:])
        sub_count = max(0, len(parts) - num_suffix - 1)
    else:
        # Hai tên miền không có hậu tố nhận diện trong PhishVN dùng toàn bộ host.
        domain = host
        sub_count = max(0, len(parts) - 1)
    return domain, suffix, sub_count


def calculate_entropy(text: str) -> float:
    n = len(text)
    return -sum((v / n) * math.log2(v / n) for v in Counter(text).values()) if n else 0.0


def extract_feature_dict(url: str) -> dict:
    url, parsed, host = normalize_url(url)
    clean = re.sub(r"(?i)^https?://", "", url)
    domain, suffix, sub_count = domain_parts(host)
    n = len(clean)
    letters = sum(c.isalpha() for c in clean)
    digits = sum(c.isdigit() for c in clean)
    specials = n - letters - digits
    return {
        "url_len": n,
        "dom_len": len(domain),
        "tld_len": len(suffix),
        "subdom_cnt": sub_count,
        "path_len": len(parsed.path.strip("/")),
        "query_len": len(parsed.query),
        "letter_cnt": letters,
        "digit_cnt": digits,
        "special_cnt": specials,
        "eq_cnt": clean.count("="),
        "qm_cnt": clean.count("?"),
        "amp_cnt": clean.count("&"),
        "dot_cnt": clean.count("."),
        "dash_cnt": clean.count("-"),
        "under_cnt": clean.count("_"),
        "slash_cnt": clean.count("/"),
        "letter_ratio": letters / n,
        "digit_ratio": digits / n,
        "spec_ratio": specials / n,
        "entropy": calculate_entropy(clean),
    }


def extract_features(url: str) -> pd.DataFrame:
    return pd.DataFrame([extract_feature_dict(url)], columns=FEATURES).astype(float)
