#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""datadesc — 把任意数据变成给 AI 看的“数据契约”描述。

用途
----
1. 读取一份真实数据（CSV / TSV / JSON / JSONL / XLSX / stdin），推断字段结构；
2. 输出一份面向 LLM 的描述（Markdown / JSON）：字段、类型、可空率、枚举、
   格式、模式、数值分布、嵌套结构、主键/引用关系、数据质量提示；
3. 附一份“可直接粘贴给 AI”的生成提示 + JSON Schema；
4. 能按同一份契约生成模拟数据（mock），并反向校验模拟数据是否符合契约。

示例
----
    python datadesc.py profile orders.csv
    python datadesc.py profile orders.csv -f json -o orders.spec.json
    python datadesc.py orders.jsonl --compact
    python datadesc.py mock orders.csv -n 20 -o mock.jsonl
    python datadesc.py validate mock.jsonl --source orders.csv

作者: deepseek_workspace / datadesc
许可: MIT
"""

from __future__ import annotations

import argparse
import codecs
import csv as _csv
import io
import json
import math
import os
import random
import re
import string
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

VERSION = "1.0.0"

NULL_TOKENS = {
    "", "-", "--", "null", "none", "nil", "nan", "n/a", "na",
    "null", "\\n", "undefined", "#n/a",
}

# 多行文本在描述里最多保留的字符数
SHORT_TEXT = 90
MAX_MASK_LEN = 48
MAX_FORMAT_CHECKS = 3000
MAX_COUNTER_KEYS = 4000
MAX_EXAMPLE_LEN = 200


class DatadescError(Exception):
    """可预期的用户错误（文件不存在、格式无法识别等）。"""


# ---------------------------------------------------------------------------
# 选项
# ---------------------------------------------------------------------------

@dataclass
class Options:
    max_rows: int = 50000          # 0 = 不限制
    sample_cap: int = 5000         # 每个字段的蓄水池样本上限
    max_distinct: int = 5000       # 每字段去重集合上限
    max_enum: int = 12             # 判定为枚举的最大基数
    max_examples: int = 3          # 描述里展示的示例数
    compact: bool = False          # 精简输出（少细节）
    delimiter: str | None = None
    encoding: str | None = None
    has_header: bool = True
    sheet: str | None = None
    input_format: str | None = None
    preview: int = 2               # profile 时附带生成的模拟样例条数

    @classmethod
    def from_args(cls, args) -> "Options":
        fields = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: getattr(args, k) for k in fields if hasattr(args, k)})


# ---------------------------------------------------------------------------
# 小工具
# ---------------------------------------------------------------------------

class DNum(float):
    """带“原始小数位”信息的 float。

    CSV 里的 "199.00" 转成 float 后小数位信息会丢，模拟数据就无法保持两位小数。
    这里用一个 float 子类把小数位带在身上，json 序列化不受影响。
    """

    def __new__(cls, value, decimals: int = 0):
        obj = float.__new__(cls, value)
        obj.decimals = int(decimals)  # type: ignore[attr-defined]
        return obj


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def truncate(s: str, n: int = SHORT_TEXT) -> str:
    s = str(s)
    return s if len(s) <= n else s[: n - 1] + "…"


def pct(x: float) -> str:
    if x is None:
        return "-"
    v = x * 100
    if 0 < v < 0.1:
        return "<0.1%"
    if v >= 99.95:
        return "100%"
    if abs(v - round(v)) < 1e-9:
        return f"{v:.0f}%"
    return f"{v:.1f}%"


def num(x) -> str:
    """紧凑的数字展示。"""
    if x is None:
        return "-"
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, int):
        return f"{x:,}"
    try:
        xf = float(x)
    except (TypeError, ValueError):
        return str(x)
    if math.isnan(xf) or math.isinf(xf):
        return str(xf)
    if xf == int(xf) and abs(xf) < 1e15:
        return f"{int(xf):,}"
    if abs(xf) >= 1e7 or (xf != 0 and abs(xf) < 1e-4):
        return f"{xf:.4g}"
    s = f"{xf:,.6f}".rstrip("0").rstrip(".")
    return s


def short_value(v, n: int = 40) -> str:
    if isinstance(v, str):
        return truncate(v, n)
    return json.dumps(v, ensure_ascii=False, default=str)


def jsonable(v, depth: int = 0):
    """把任意值变成可 json.dumps 且有长度上限的结构（给样例用）。"""
    if depth > 8:
        return "…"
    if isinstance(v, dict):
        return {str(k): jsonable(x, depth + 1) for k, x in list(v.items())[:60]}
    if isinstance(v, (list, tuple)):
        return [jsonable(x, depth + 1) for x in list(v)[:60]]
    if isinstance(v, str):
        return v if len(v) <= 300 else v[:299] + "…"
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return str(v)
    if isinstance(v, (datetime, date)):
        return v.isoformat()
    if isinstance(v, Decimal):
        return float(v)
    return v


def type_of(v) -> str:
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, int):
        return "integer"
    if isinstance(v, float):
        return "number"
    if isinstance(v, str):
        return "string"
    if isinstance(v, (list, tuple)):
        return "array"
    if isinstance(v, dict):
        return "object"
    return "string"


def _child_path(parent: str, key: str) -> str:
    if re.fullmatch(r"[A-Za-z_]\w*", key or ""):
        return f"{parent}.{key}"
    return parent + '["' + str(key).replace('"', '\\"') + '"]'


_ID_NAME_RE = re.compile(r"(^|_)(id|uuid|guid|code|key|sn|no)$|(序号|编号|代码|编码)$", re.IGNORECASE)


# ---------------------------------------------------------------------------
# 文本解码 / 格式嗅探
# ---------------------------------------------------------------------------

def _chunk_is_utf8(chunk: bytes) -> bool:
    """容忍块首/块尾被截断的多字节字符。"""
    if not chunk:
        return True
    n = len(chunk)
    for start in range(0, min(4, n)):
        for end in range(0, min(4, n - start)):
            try:
                chunk[start: n - end].decode("utf-8")
                return True
            except UnicodeDecodeError:
                continue
    return False


def decode_bytes(data: bytes) -> tuple[str, str]:
    if data.startswith(codecs.BOM_UTF8):
        return data.decode("utf-8-sig", "replace"), "utf-8-sig"
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", "replace"), "utf-16"
    try:
        return data.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        pass
    for enc in ("gb18030", "big5", "cp1252"):
        try:
            return data.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", "replace"), "utf-8"


def detect_file_encoding(path: str) -> str:
    size = os.path.getsize(path)
    chunks: list[bytes] = []
    with open(path, "rb") as f:
        head = f.read(65536)
        if head.startswith(codecs.BOM_UTF8):
            return "utf-8-sig"
        if head[:2] in (b"\xff\xfe", b"\xfe\xff"):
            return "utf-16"
        chunks.append(head)
        if size > 3 * 65536:
            f.seek(size // 2)
            chunks.append(f.read(65536))
            f.seek(max(0, size - 65536))
            chunks.append(f.read(65536))
    if all(_chunk_is_utf8(c) for c in chunks):
        return "utf-8"
    return "gb18030"


def sniff_delimiter(sample: str) -> str:
    best, best_n = ",", 0
    for d in (",", "\t", ";", "|"):
        n = sample.count(d)
        if n > best_n:
            best, best_n = d, n
    return best


def sniff_text(text: str) -> str:
    s = text.lstrip()
    if not s:
        return "csv"
    if s[0] in "[{":
        try:
            json.loads(text)
            return "json"
        except json.JSONDecodeError:
            return "jsonl"
    lines = [ln for ln in text.splitlines()[:8] if ln.strip()]
    if lines and all(ln.lstrip().startswith("{") for ln in lines):
        try:
            for ln in lines:
                json.loads(ln)
            return "jsonl"
        except json.JSONDecodeError:
            pass
    return "csv"


# ---------------------------------------------------------------------------
# 读取数据
# ---------------------------------------------------------------------------

def coerce_cell(s):
    """CSV 单元格 -> Python 值（尽量保留语义，但不破坏前导零等格式）。"""
    if s is None:
        return None
    t = s.strip()
    if t.lower() in NULL_TOKENS:
        return None
    if 1 <= len(t) <= 32:
        low = t.lower()
        if low == "true":
            return True
        if low == "false":
            return False
        # 超过 15 位的纯数字一般是编号/证件号，转 int 会丢前导位并让 JS 端失真，按字符串保留
        if re.fullmatch(r"-?(0|[1-9]\d{0,14})", t):
            try:
                return int(t)
            except ValueError:
                pass
        m = re.fullmatch(r"-?(0|[1-9]\d{0,15})\.(\d{1,10})", t)
        if m:
            try:
                return DNum(float(t), len(m.group(2)))
            except ValueError:
                pass
    return s


def _clean_header(row) -> list[str]:
    out: list[str] = []
    seen: Counter = Counter()
    for i, h in enumerate(row):
        name = str(h).strip().lstrip("\ufeff") if h is not None else ""
        if not name:
            name = f"col_{i + 1}"
        if name in seen:
            seen[name] += 1
            name = f"{name}_{seen[name]}"
        else:
            seen[name] = 1
        out.append(name)
    return out


def _limit(records: list, opts: Options, meta: dict) -> list:
    if opts.max_rows and len(records) > opts.max_rows:
        meta["truncated"] = True
        meta["total_rows"] = len(records)
        return records[: opts.max_rows]
    return records


def _csv_lines(lines, meta: dict, opts: Options):
    sample = ""
    # lines 可能是 list (stdin) 或文件迭代器；为了嗅探分隔符，先取前若干行拼一下
    if isinstance(lines, list):
        sample = "\n".join(lines[:50])
        iterator = iter(lines)
    else:
        iterator = lines
    delim = opts.delimiter or meta.get("delimiter") or sniff_delimiter(sample or "\t\t,")
    meta["delimiter"] = delim
    reader = _csv.reader(iterator, delimiter=delim, quotechar='"', doublequote=True)
    header: list[str] | None = None
    records: list[dict] = []
    ragged = 0
    for row in reader:
        if header is None and opts.has_header:
            header = _clean_header(row)
            continue
        if header is None:
            header = [f"col_{i + 1}" for i in range(len(row))]
        if not row:
            continue
        if opts.max_rows and len(records) >= opts.max_rows:
            meta["truncated"] = True
            break
        if len(row) != len(header):
            ragged += 1
            if len(row) < len(header):
                row = row + [None] * (len(header) - len(row))
            else:
                row = row[: len(header)]
        records.append({k: coerce_cell(v) for k, v in zip(header, row)})
    if ragged:
        meta["notes"].append(f"{ragged} 行列数与表头不一致，已补齐/截断")
    return records, header or []


def _normalize_records(data, meta: dict):
    """把任意 JSON 值规范成“记录列表”。"""
    if isinstance(data, list):
        if data and all(isinstance(x, dict) for x in data):
            return data, None
        # 标量数组 / 数组的数组：包一层 value
        return [{"value": x} for x in data], None
    if isinstance(data, dict):
        arrays = [
            (k, v) for k, v in data.items()
            if isinstance(v, list) and v and all(isinstance(x, dict) for x in v)
        ]
        if len(arrays) == 1 and len(data) <= 3:
            meta["unwrapped"] = arrays[0][0]
            meta["notes"].append(f"已从顶层字段 `{arrays[0][0]}` 解包记录数组")
            return arrays[0][1], None
        dict_values = [v for v in data.values() if isinstance(v, dict)]
        if len(dict_values) >= 2 and len(dict_values) == len(data):
            meta["unwrapped"] = "values"
            meta["notes"].append("顶层对象的每个值被当作一条记录（键被忽略）")
            return list(data.values()), None
        return [data], None
    return [{"value": data}], None


def _json_text(text: str, meta: dict, opts: Options):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        recs, cols = _jsonl_lines(text.splitlines(), meta, opts)
        if recs:
            meta["format"] = "jsonl"
            meta["notes"].append("JSON 整体解析失败，已按 JSONL 逐行解析")
            return recs, cols
        raise DatadescError(f"JSON 解析失败: {exc}") from exc
    records, columns = _normalize_records(data, meta)
    total = len(records)
    records = _limit(records, opts, meta)
    meta["total_rows"] = total
    return records, columns


def _jsonl_lines(lines, meta: dict, opts: Options):
    records: list = []
    bad = 0
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if opts.max_rows and len(records) >= opts.max_rows:
            meta["truncated"] = True
            break
        try:
            records.append(json.loads(s))
        except json.JSONDecodeError:
            bad += 1
    if bad:
        meta["notes"].append(f"跳过 {bad} 行无法解析的内容")
    return _normalize_records(records, meta)


def _xlsx_value(v):
    if isinstance(v, datetime):
        return v.isoformat(sep=" ")
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, Decimal):
        return float(v)
    return v


def _load_xlsx(path: str, meta: dict, opts: Options):
    try:
        import openpyxl  # type: ignore
    except ImportError as exc:  # pragma: no cover - 环境相关
        raise DatadescError("读取 .xlsx 需要 openpyxl，请先 `pip install openpyxl`") from exc
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        ws = wb[opts.sheet] if opts.sheet else wb.worksheets[0]
        meta["sheet"] = ws.title
        header: list[str] | None = None
        records: list[dict] = []
        for row in ws.iter_rows(values_only=True):
            if header is None and opts.has_header:
                header = _clean_header([_xlsx_value(c) for c in row])
                continue
            if header is None:
                header = [f"col_{i + 1}" for i in range(len(row))]
            if opts.max_rows and len(records) >= opts.max_rows:
                meta["truncated"] = True
                break
            if row is None or all(c is None for c in row):
                continue
            row = list(row) + [None] * (len(header) - len(row))
            records.append({k: _xlsx_value(v) for k, v in zip(header, row)})
        return records, header or []
    finally:
        wb.close()


def load_any(source: str, opts: Options):
    """读取数据源，返回 (records, meta, columns)。

    source: 文件路径或 "-"（stdin）
    """
    meta: dict = {
        "name": "<stdin>" if source == "-" else os.path.basename(source),
        "path": None if source == "-" else os.path.abspath(source),
        "format": None,
        "encoding": None,
        "delimiter": None,
        "rows_read": 0,
        "truncated": False,
        "notes": [],
    }

    if source == "-":
        data = sys.stdin.buffer.read()
        text, enc = decode_bytes(data)
        meta["encoding"] = enc
        fmt = opts.input_format or sniff_text(text)
        meta["format"] = fmt
        if fmt == "json":
            records, columns = _json_text(text, meta, opts)
        elif fmt == "jsonl":
            records, columns = _jsonl_lines(text.splitlines(), meta, opts)
        else:
            meta["delimiter"] = opts.delimiter or sniff_delimiter(text[:65536])
            records, columns = _csv_lines(text.splitlines(), meta, opts)
        records = _limit(records, opts, meta)
        meta["rows_read"] = len(records)
        return records, meta, columns

    p = Path(source)
    if not p.is_file():
        raise DatadescError(f"找不到文件: {source}")
    ext = p.suffix.lower()
    encoding = opts.encoding or detect_file_encoding(str(p))
    meta["encoding"] = encoding

    if ext in (".xlsx", ".xlsm"):
        meta["format"] = "xlsx"
        records, columns = _load_xlsx(str(p), meta, opts)
    elif ext in (".jsonl", ".ndjson", ".jsonlines", ".jl"):
        meta["format"] = "jsonl"
        with open(p, "r", encoding=encoding, errors="replace", newline="") as f:
            records, columns = _jsonl_lines(f, meta, opts)
    elif ext == ".json":
        meta["format"] = "json"
        text = p.read_text(encoding=encoding, errors="replace")
        records, columns = _json_text(text, meta, opts)
    elif ext in (".csv", ".tsv", ".tab", ".txt", ".dat") or not ext:
        meta["format"] = "csv"
        if ext in (".tsv", ".tab"):
            meta["delimiter"] = "\t"
        with open(p, "r", encoding=encoding, errors="replace", newline="") as f:
            head = f.read(65536)
            f.seek(0)
            if opts.delimiter is None and meta["delimiter"] is None:
                meta["delimiter"] = sniff_delimiter(head)
            records, columns = _csv_lines(f, meta, opts)
    else:
        meta["format"] = "csv"
        with open(p, "r", encoding=encoding, errors="replace", newline="") as f:
            head = f.read(65536)
            f.seek(0)
            meta["delimiter"] = opts.delimiter or sniff_delimiter(head)
            records, columns = _csv_lines(f, meta, opts)

    if opts.max_rows and len(records) >= opts.max_rows and ext not in (".json",):
        meta["truncated"] = True
    meta["rows_read"] = len(records)
    if encoding not in ("utf-8", "utf-8-sig", "utf-16"):
        meta["notes"].append(f"编码检测为 {encoding}")
    return records, meta, columns


# ---------------------------------------------------------------------------
# 统计累加
# ---------------------------------------------------------------------------

class Node:
    """一个字段路径上的取值统计。"""

    def __init__(self, path: str):
        self.path = path
        self.obs = 0            # 出现次数（含 null）
        self.null = 0
        self.types: Counter = Counter()
        # 数值
        self.num_n = 0
        self.num_min = math.inf
        self.num_max = -math.inf
        self.mean = 0.0
        self.m2 = 0.0
        self.int_n = 0
        self.decimals = 0
        self.neg_n = 0
        # 字符串
        self.str_n = 0
        self.str_len_min = 1 << 30
        self.str_len_max = 0
        self.str_len_sum = 0
        self.distinct: set = set()
        self.distinct_overflow = False
        self.counter: Counter = Counter()
        self.counter_overflow = False
        self.samples: list = []
        self.seen = 0
        self.fmt_hits: Counter = Counter()
        self.fmt_checked = 0
        self.mask_hits: Counter = Counter()
        self.tmin: datetime | None = None
        self.tmax: datetime | None = None
        self.style: str | None = None
        # 布尔
        self.true_n = 0
        self.false_n = 0
        # 复合
        self.children: dict[str, "Node"] = {}
        self.items: "Node | None" = None
        self.arr_n = 0
        self.arr_len_min = 1 << 30
        self.arr_len_max = 0


def _reservoir(node: Node, value, rng: random.Random, cap: int) -> None:
    if cap <= 0:
        return
    node.seen += 1
    if len(node.samples) < cap:
        node.samples.append(value)
    else:
        j = rng.randrange(node.seen)
        if j < cap:
            node.samples[j] = value


def _add_distinct(node: Node, value, opts: Options) -> None:
    if node.distinct_overflow:
        return
    if isinstance(value, (str, int, float, bool)):
        node.distinct.add(value)
        if len(node.distinct) > opts.max_distinct:
            node.distinct_overflow = True


def _add_counter(node: Node, value) -> None:
    if node.counter_overflow:
        return
    node.counter[value] += 1
    if len(node.counter) > MAX_COUNTER_KEYS:
        node.counter_overflow = True
        node.counter = Counter()


def _decimals_of(value) -> int:
    if isinstance(value, int):
        return 0
    if isinstance(value, DNum):
        return int(getattr(value, "decimals", 0))
    s = repr(float(value))
    if "e" in s or "E" in s:
        return 6
    if "." in s:
        return min(6, len(s.split(".", 1)[1]))
    return 0


def mask_of(s: str) -> str:
    """把字符串变成形状模板：数字->#，大写->A，小写->a，其余原样保留。"""
    out = []
    for ch in s:
        if ch.isdigit():
            out.append("#")
        elif ch.isalpha():
            if ch.islower():
                out.append("a")
            elif ch.isupper():
                out.append("A")
            else:
                out.append(ch)
        else:
            out.append(ch)
    return "".join(out)


_FORMATS: list[tuple[str, re.Pattern]] = [
    ("uuid", re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")),
    ("email", re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")),
    ("url", re.compile(r"^https?://\S+$", re.IGNORECASE)),
    ("ipv4", re.compile(r"^(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)$")),
    ("ipv6", re.compile(r"^(?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{0,4}$")),
    ("datetime", re.compile(r"^\d{4}[-/.]\d{1,2}[-/.]\d{1,2}[T ]\d{1,2}:\d{2}(:\d{2}(\.\d{1,6})?)?(Z|[+-]\d{2}:?\d{2})?$")),
    ("date", re.compile(r"^\d{4}[-/.]\d{1,2}[-/.]\d{1,2}$")),
    ("time", re.compile(r"^\d{1,2}:\d{2}(:\d{2})?$")),
    ("version", re.compile(r"^\d+(?:\.\d+){1,3}$")),
    ("percent", re.compile(r"^-?\d+(?:\.\d+)?\s?%$")),
    ("currency", re.compile(r"^[¥$€£￥]\s?-?[\d,]+(?:\.\d+)?$")),
    ("phone_cn", re.compile(r"^(?:\+?86[- ]?)?1[3-9]\d{9}$")),
    ("credit_code", re.compile(r"^[0-9A-HJ-NPQRTUWXY]{18}$")),
    ("bool_str", re.compile(r"^(?:true|false|yes|no|是|否|y|n)$", re.IGNORECASE)),
    ("int_str", re.compile(r"^-?\d+$")),
    ("float_str", re.compile(r"^-?\d+\.\d+$")),
]

_DT_FORMATS = [
    "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M",
    "%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M",
    "%Y-%m-%d", "%Y/%m/%d %H:%M:%S", "%Y/%m/%d", "%Y.%m.%d",
    "%H:%M:%S", "%H:%M",
]


def detect_format(s: str) -> str | None:
    for name, rx in _FORMATS:
        if rx.match(s):
            return name
    return None


def parse_dt(s: str) -> datetime | None:
    t = s.strip()
    if not t:
        return None
    v = t[:-1] + "+00:00" if t.endswith("Z") else t
    for fmt in _DT_FORMATS:
        try:
            return datetime.strptime(v, fmt)
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(v)
    except ValueError:
        return None


def _common_prefix(strs: list[str]) -> str:
    if not strs:
        return ""
    p = strs[0]
    for s in strs[1:]:
        i = 0
        while i < len(p) and i < len(s) and p[i] == s[i]:
            i += 1
        p = p[:i]
        if not p:
            break
    return p


def _common_suffix(strs: list[str]) -> str:
    if not strs:
        return ""
    p = strs[0]
    for s in strs[1:]:
        i = 0
        while i < len(p) and i < len(s) and p[-1 - i] == s[-1 - i]:
            i += 1
        p = p[len(p) - i:]
        if not p:
            break
    return p


def style_of(s: str) -> str:
    if re.search(r"\d{4}/\d", s):
        return "slash"
    if re.search(r"\d{4}\.\d", s):
        return "dot"
    if "T" in s:
        return "iso"
    if re.fullmatch(r"\d{1,2}:\d{2}(:\d{2})?", s.strip()):
        return "time"
    return "space"


def _add_string(node: Node, s: str, opts: Options, rng: random.Random) -> None:
    node.str_n += 1
    ln = len(s)
    node.str_len_sum += ln
    if ln < node.str_len_min:
        node.str_len_min = ln
    if ln > node.str_len_max:
        node.str_len_max = ln
    key = s if ln <= MAX_EXAMPLE_LEN else s[:MAX_EXAMPLE_LEN]
    _add_distinct(node, key, opts)
    _add_counter(node, key)
    _reservoir(node, key, rng, opts.sample_cap)
    if ln <= MAX_MASK_LEN:
        node.mask_hits[mask_of(s)] += 1
    if ln <= 200 and node.fmt_checked < MAX_FORMAT_CHECKS:
        node.fmt_checked += 1
        fmt = detect_format(s.strip())
        if fmt:
            node.fmt_hits[fmt] += 1
            if fmt in ("date", "datetime", "time"):
                dt = parse_dt(s.strip())
                if dt is not None:
                    if node.tmin is None or dt < node.tmin:
                        node.tmin = dt
                    if node.tmax is None or dt > node.tmax:
                        node.tmax = dt
                    if node.style is None:
                        node.style = style_of(s)


def _add_number(node: Node, v, kind: str, opts: Options, rng: random.Random) -> None:
    x = float(v)
    node.num_n += 1
    if x < node.num_min:
        node.num_min = x
    if x > node.num_max:
        node.num_max = x
    d = x - node.mean
    node.mean += d / node.num_n
    node.m2 += d * (x - node.mean)
    if kind == "integer":
        node.int_n += 1
    if x < 0:
        node.neg_n += 1
    node.decimals = max(node.decimals, min(_decimals_of(v), 8))
    _add_distinct(node, v, opts)
    _add_counter(node, v)
    _reservoir(node, v, rng, opts.sample_cap)


def add_value(node: Node, v, opts: Options, rng: random.Random) -> None:
    node.obs += 1
    if v is None:
        node.null += 1
        return
    t = type_of(v)
    node.types[t] += 1
    if t in ("integer", "number"):
        _add_number(node, v, t, opts, rng)
    elif t == "string":
        _add_string(node, v, opts, rng)
    elif t == "boolean":
        if v:
            node.true_n += 1
        else:
            node.false_n += 1
        _add_distinct(node, v, opts)
        _reservoir(node, v, rng, opts.sample_cap)
    elif t == "array":
        node.arr_n += 1
        ln = len(v)
        node.arr_len_sum = getattr(node, "arr_len_sum", 0) + ln
        node.arr_len_min = min(node.arr_len_min, ln)
        node.arr_len_max = max(node.arr_len_max, ln)
        if node.items is None:
            node.items = Node(node.path + "[]")
        for item in v:
            add_value(node.items, item, opts, rng)
    elif t == "object":
        for k, val in v.items():
            child = node.children.get(k)
            if child is None:
                child = Node(_child_path(node.path, k))
                node.children[k] = child
            add_value(child, val, opts, rng)


# ---------------------------------------------------------------------------
# 汇总为契约
# ---------------------------------------------------------------------------

def clean_path(path: str) -> str:
    p = path
    if p == "$":
        return "record"
    if p.startswith("$[]"):
        p = p[3:]
    p = p.lstrip(".")
    return p or "record"


def field_name(path: str) -> str:
    p = str(path)
    if p.endswith('"]'):
        i = p.rfind('["')
        if i >= 0:
            return p[i + 2:-2]
    leaf = clean_path(p).split(".")[-1]
    leaf = leaf.split("[")[0]
    leaf = leaf.strip('[]"')
    return leaf


_HINTS: list[tuple[re.Pattern, str]] = [
    (re.compile(r"(^|_)(id|uuid|guid)$", re.I), "标识符"),
    (re.compile(r"(_at|_time|timestamp|time)$|(时间|时刻)$", re.I), "时间点"),
    (re.compile(r"(_date|^date$|日期$)", re.I), "日期"),
    (re.compile(r"(email|mail|邮箱)", re.I), "邮箱"),
    (re.compile(r"(信用代码|credit_?code|uscc)", re.I), "统一社会信用代码（18 位）"),
    (re.compile(r"(^序号$|编号|_no$|编码$)", re.I), "序号/编号"),
    (re.compile(r"(phone|mobile|tel|电话|手机)", re.I), "电话"),
    (re.compile(r"(price|amount|total|fee|cost|salary|balance|revenue|payment|money|金额|月薪|薪资|费用|单价)", re.I), "金额，通常保留 2 位小数"),
    (re.compile(r"(qty|quantity|count|stock|数量|库存|件数)", re.I), "数量，通常为非负整数"),
    (re.compile(r"(rate|ratio|percent|pct|discount|比率|折扣|费率|占比)", re.I), "比率"),
    (re.compile(r"(lat|latitude|纬度)", re.I), "纬度（-90 ~ 90）"),
    (re.compile(r"(lng|lon|longitude|经度)", re.I), "经度（-180 ~ 180）"),
    (re.compile(r"(url|link|href|website|网址|链接)", re.I), "URL"),
    (re.compile(r"(^ip$|ip_?addr|ipaddress)", re.I), "IP 地址"),
    (re.compile(r"(status|state|type|category|kind|level|stage|gender|sex|状态|类型|分类|渠道|等级)", re.I), "分类/枚举"),
    (re.compile(r"(desc|remark|comment|note|memo|content|summary|备注|描述|说明|摘要)", re.I), "自由文本"),
    (re.compile(r"(address|addr|city|province|country|region|street|地址|省|城市|市$|区县|街道)", re.I), "地址/地区"),
    (re.compile(r"(version|_ver$|^ver$|版本)", re.I), "版本号"),
    (re.compile(r"(^is_|^has_|_flag$|enabled|active|deleted|是否)", re.I), "布尔标记"),
]


def semantic_hint(name: str) -> str | None:
    for rx, hint in _HINTS:
        if rx.search(name or ""):
            return hint
    return None


def _quantile(sorted_vals: list[float], q: float) -> float | None:
    if not sorted_vals:
        return None
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    pos = (len(sorted_vals) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac


def _example_value(v):
    if isinstance(v, str):
        return truncate(v, 60)
    return v


def finalize(node: Node, opts: Options, parent_obs: int | None = None) -> dict:
    total = node.obs
    nulls = node.null
    nonnull = total - nulls
    types = {k: v for k, v in node.types.items() if k != "null"}
    tn = sum(types.values())
    spec: dict = {"path": clean_path(node.path)}

    parent = parent_obs if (parent_obs is not None and parent_obs > 0) else None
    if parent:
        spec["present_rate"] = round(total / parent, 4)
        spec["missing"] = max(0, parent - total)

    nums = types.get("integer", 0) + types.get("number", 0)
    if tn == 0:
        kind = "null"
    elif nums == tn:
        kind = "integer" if types.get("number", 0) == 0 else "number"
    elif types.get("string", 0) == tn:
        kind = "string"
    elif types.get("boolean", 0) == tn:
        kind = "boolean"
    elif types.get("object", 0) == tn:
        kind = "object"
    elif types.get("array", 0) == tn:
        kind = "array"
    else:
        kind = "mixed"

    spec["kind"] = kind
    if parent:
        spec["nullable"] = parent > nonnull
        spec["null_rate"] = round((parent - nonnull) / parent, 4)
    else:
        spec["nullable"] = nulls > 0
        spec["null_rate"] = round(nulls / total, 4) if total else 0.0
    spec["observed"] = total
    if len(types) > 1:
        spec["types"] = {k: round(v / tn, 4) for k, v in types.items()}

    distinct_capped = node.distinct_overflow
    spec["distinct"] = len(node.distinct)
    spec["distinct_capped"] = distinct_capped
    spec["unique"] = bool(
        nonnull >= 8
        and nulls == 0
        and (parent is None or total == parent)
        and not distinct_capped
        and len(node.distinct) == nonnull
        and kind in ("string", "integer", "number", "boolean")
    )

    if kind in ("string", "integer", "number", "boolean") and not distinct_capped and len(node.distinct) == 1 and (nonnull >= 2 or total == 1):
        spec["constant"] = True
        spec["constant_value"] = _example_value(next(iter(node.distinct)))

    # 枚举
    if kind in ("string", "integer", "number") and not distinct_capped and 1 <= len(node.distinct) <= opts.max_enum and nonnull >= 3:
        counts = list(node.counter.items())
        covered = sum(c for _, c in counts)
        if counts and covered >= nonnull * 0.98 and (len(counts) == 1 or len(counts) <= max(2, nonnull * 0.5)):
            counts.sort(key=lambda kv: (-kv[1], str(kv[0])))
            spec["enum"] = [
                {"value": _example_value(v), "rate": round(c / covered, 4)}
                for v, c in counts[: opts.max_enum]
            ]

    # 字符串：长度 / 格式 / 模式
    if kind in ("string", "mixed") and node.str_n:
        spec["min_length"] = int(node.str_len_min)
        spec["max_length"] = int(node.str_len_max)
        spec["avg_length"] = round(node.str_len_sum / node.str_n, 1)
        if node.str_len_max > 200 or spec["avg_length"] > 60:
            spec["text"] = True

    if kind == "string" and not spec.get("constant") and not spec.get("enum") and not spec.get("text"):
        if node.fmt_checked and node.fmt_hits:
            fmt, hits = node.fmt_hits.most_common(1)[0]
            if hits / node.fmt_checked >= 0.95:
                spec["format"] = fmt
                if fmt == "credit_code":
                    # 18 位纯数字也可能是身份证号/流水号；字段名没有信用代码语义时降级
                    strs = [s for s in node.samples if isinstance(s, str)]
                    if strs and all(s.isdigit() for s in strs) and not re.search(
                        r"(信用|credit|uscc|统一社会)", field_name(node.path), re.I
                    ):
                        spec["format"] = "int_str"
                if fmt in ("date", "datetime", "time") and node.tmin is not None:
                    spec["range"] = [
                        node.tmin.isoformat(sep=" ") if fmt != "date" else node.tmin.date().isoformat(),
                        node.tmax.isoformat(sep=" ") if fmt != "date" else node.tmax.date().isoformat(),
                    ]
                    style = node.style or "iso"
                    strs = [s for s in node.samples if isinstance(s, str)]
                    if fmt == "datetime" and strs and all(s.rstrip().endswith("Z") for s in strs):
                        style = "iso_z"
                    spec["style"] = style

    if kind == "string" and not any(spec.get(k) for k in ("constant", "enum", "format", "text")):
        masked_total = sum(node.mask_hits.values())
        if node.mask_hits and masked_total >= max(3, node.str_n * 0.9):
            mask, cnt = node.mask_hits.most_common(1)[0]
            if (
                cnt / masked_total >= 0.9
                and "#" in mask
                and ("A" in mask or "a" in mask)
                and 2 <= len(mask) <= MAX_MASK_LEN
            ):
                spec["pattern"] = mask
                strs = [s for s in node.samples if isinstance(s, str) and len(s) == len(mask)]
                if len(strs) >= 3:
                    pre = _common_prefix(strs)
                    suf = _common_suffix(strs)
                    # 公共前后缀可能吞掉递增的流水号（如 ORD-00xx 前缀被算成 "ORD-00"），
                    # 去掉紧贴可变数字的尾/首数字，只保留真正的字面前缀。
                    pre = pre.rstrip("0123456789")
                    suf = suf.lstrip("0123456789")
                    if pre and len(pre) <= 12:
                        spec["prefix"] = pre
                    if suf and len(suf) <= 12 and len(pre) + len(suf) < len(mask):
                        spec["suffix"] = suf

    # 数值
    if kind in ("integer", "number") and node.num_n:
        vals = sorted(float(v) for v in node.samples if isinstance(v, (int, float)) and not isinstance(v, bool))
        p25, p50, p75 = (_quantile(vals, q) for q in (0.25, 0.5, 0.75))
        mn, mx = node.num_min, node.num_max
        if kind == "integer":
            mn, mx = int(round(mn)), int(round(mx))
        else:
            mn, mx = round(mn, 6), round(mx, 6)
        std = math.sqrt(node.m2 / node.num_n) if node.num_n else 0.0
        spec["stats"] = {
            "min": mn,
            "max": mx,
            "mean": round(node.mean, 6),
            "std": round(std, 6),
            "p25": round(p25, 6) if p25 is not None else None,
            "p50": round(p50, 6) if p50 is not None else None,
            "p75": round(p75, 6) if p75 is not None else None,
            "decimals": int(node.decimals),
            "negative": int(node.neg_n),
            "count": int(node.num_n),
        }

    if kind == "boolean":
        bt = node.true_n + node.false_n
        spec["stats"] = {"true_rate": round(node.true_n / bt, 4) if bt else 0.0, "count": bt}

    # 复合
    if kind == "object" and node.children:
        spec["children"] = {k: finalize(child, opts, total) for k, child in node.children.items()}
    if kind in ("array", "mixed") and node.items is not None:
        spec["min_items"] = int(node.arr_len_min) if node.arr_n else 0
        spec["max_items"] = int(node.arr_len_max) if node.arr_n else 0
        spec["items"] = finalize(node.items, opts)
    if kind == "mixed" and node.children:
        spec["children"] = {k: finalize(child, opts, total) for k, child in node.children.items()}

    # 示例
    if kind in ("string", "integer", "number", "boolean", "mixed"):
        seen = set()
        examples = []
        for v in node.samples:
            if isinstance(v, (dict, list)):
                continue
            key = json.dumps(v, ensure_ascii=False, default=str)
            if key in seen:
                continue
            seen.add(key)
            examples.append(_example_value(v))
            if len(examples) >= opts.max_examples:
                break
        if examples:
            spec["examples"] = examples

    hint = semantic_hint(field_name(node.path))
    if hint:
        spec["hint"] = hint
    return spec


def flatten_spec(spec: dict) -> list[dict]:
    """树的先序扁平化；保留每个节点的标量信息（不含 children/items）。"""
    out: list[dict] = []

    def walk(node: dict):
        row = {k: v for k, v in node.items() if k not in ("children", "items")}
        if node.get("kind") == "object":
            row["keys"] = len(node.get("children") or {})
        if node.get("kind") == "array" and node.get("items"):
            row["items_kind"] = node["items"].get("kind")
        out.append(row)
        for child in (node.get("children") or {}).values():
            walk(child)
        if node.get("items"):
            walk(node["items"])

    walk(spec)
    return out


def find_relations(root: Node) -> list[dict]:
    leaves: list[Node] = []

    def walk(n: Node):
        if n.children:
            for c in n.children.values():
                walk(c)
        if n.items is not None:
            walk(n.items)
        if not n.children and n.items is None:
            if 2 <= len(n.distinct) <= 5000 and not n.distinct_overflow:
                if n.types.get("string") or n.types.get("integer") or n.types.get("number"):
                    leaves.append(n)

    walk(root)
    leaves = leaves[:60]
    rels: list[dict] = []
    seen_pairs: set[tuple[str, str]] = set()
    for i, a in enumerate(leaves):
        for b in leaves[i + 1:]:
            sa, sb = a.distinct, b.distinct
            if not sa or not sb:
                continue
            inter = len(sa & sb)
            if inter == 0:
                continue
            pa, pb = clean_path(a.path), clean_path(b.path)
            pair = (pa, pb) if pa < pb else (pb, pa)
            if pair in seen_pairs:
                continue
            ra, rb = inter / len(sa), inter / len(sb)
            if ra >= 0.98 and len(sa) < len(sb) * 0.9:
                seen_pairs.add(pair)
                rels.append({
                    "left": pa, "right": pb, "type": "subset", "coverage": round(ra, 4),
                    "note": f"`{pa}` 的取值几乎都出现在 `{pb}` 中（疑似外键或共享枚举域）",
                })
            elif rb >= 0.98 and len(sb) < len(sa) * 0.9:
                seen_pairs.add(pair)
                rels.append({
                    "left": pb, "right": pa, "type": "subset", "coverage": round(rb, 4),
                    "note": f"`{pb}` 的取值几乎都出现在 `{pa}` 中（疑似外键或共享枚举域）",
                })
            elif set(sa) == set(sb) and len(sa) >= 3:
                seen_pairs.add(pair)
                rels.append({
                    "left": pa, "right": pb, "type": "same_domain", "coverage": 1.0,
                    "note": f"`{pa}` 与 `{pb}` 的取值集合完全相同（重复列或同域枚举）",
                })
    return rels


def _count_duplicates(records: list) -> int:
    seen: set[str] = set()
    dup = 0
    for rec in records:
        try:
            key = json.dumps(rec, sort_keys=True, ensure_ascii=False, default=str)
        except (TypeError, ValueError):
            continue
        if key in seen:
            dup += 1
        else:
            seen.add(key)
    return dup


def mask_to_regex(mask: str) -> str:
    out = []
    for ch in mask:
        if ch == "#":
            out.append(r"\d")
        elif ch == "A":
            out.append(r"[A-Z]")
        elif ch == "a":
            out.append(r"[a-z]")
        else:
            out.append(re.escape(ch))
    return "^" + "".join(out) + "$"


_FORMAT_SCHEMA = {
    "uuid": "uuid", "email": "email", "url": "uri", "ipv4": "ipv4", "ipv6": "ipv6",
    "date": "date", "datetime": "date-time", "time": "time",
}


def _wrap_nullable(schema: dict, spec: dict) -> dict:
    if not spec.get("nullable"):
        return schema
    if schema.get("type") == "null":
        return schema
    return {"anyOf": [schema, {"type": "null"}]}


def _type_schema(kind: str) -> dict:
    if kind == "null":
        return {"type": "null"}
    return {"type": kind}


def to_json_schema(spec: dict) -> dict:
    kind = spec.get("kind")
    if spec.get("constant") and "constant_value" in spec:
        return _wrap_nullable({"const": jsonable(spec["constant_value"])}, spec)
    if spec.get("enum"):
        vals = [jsonable(e["value"]) for e in spec["enum"]]
        return _wrap_nullable({"enum": vals}, spec)
    if kind == "null":
        return {"type": "null"}
    if kind == "mixed":
        subs = [_type_schema(t) for t in (spec.get("types") or {"string": 1})]
        schema = {"anyOf": subs} if len(subs) > 1 else (subs[0] if subs else {})
        return _wrap_nullable(schema, spec)
    if kind == "object":
        children = spec.get("children") or {}
        props = {k: to_json_schema(v) for k, v in children.items()}
        required = [
            k for k, v in children.items()
            if v.get("present_rate", 1) >= 0.999 and not v.get("nullable")
        ]
        schema: dict = {"type": "object", "properties": props, "additionalProperties": True}
        if required:
            schema["required"] = required
        return _wrap_nullable(schema, spec)
    if kind == "array":
        schema = {"type": "array", "items": to_json_schema(spec["items"]) if spec.get("items") else {}}
        if spec.get("min_items") is not None:
            schema["minItems"] = int(spec["min_items"])
        if spec.get("max_items") is not None:
            schema["maxItems"] = int(spec["max_items"])
        return _wrap_nullable(schema, spec)
    if kind == "string":
        schema = {"type": "string"}
        fmt = spec.get("format")
        if fmt in _FORMAT_SCHEMA:
            schema["format"] = _FORMAT_SCHEMA[fmt]
        if spec.get("pattern"):
            schema["pattern"] = mask_to_regex(spec["pattern"])
        if spec.get("min_length") is not None and not spec.get("pattern"):
            schema["minLength"] = int(spec["min_length"])
        if spec.get("max_length") is not None and not spec.get("pattern"):
            schema["maxLength"] = int(spec["max_length"])
        return _wrap_nullable(schema, spec)
    if kind in ("integer", "number"):
        schema = {"type": kind}
        st = spec.get("stats") or {}
        if st.get("min") is not None:
            schema["minimum"] = st["min"]
        if st.get("max") is not None:
            schema["maximum"] = st["max"]
        dec = int(st.get("decimals") or 0)
        if kind == "number" and 1 <= dec <= 4:
            schema["multipleOf"] = round(10 ** -dec, 10)
        return _wrap_nullable(schema, spec)
    if kind == "boolean":
        return _wrap_nullable({"type": "boolean"}, spec)
    return {}


def _make_warnings(flat: list[dict], rows: int, dup_rows: int, meta: dict) -> list[str]:
    out: list[str] = []
    for f in flat:
        p = f["path"]
        if p == "record":
            continue
        k = f.get("kind")
        if k == "null":
            out.append(f"`{p}` 全为空值")
            continue
        nr = f.get("null_rate") or 0
        if nr >= 0.2 and f.get("observed", 0) >= 5:
            out.append(f"`{p}` 缺失率 {pct(nr)}")
        if f.get("constant"):
            cv = f.get("constant_value")
            if cv is not None:
                out.append(f"`{p}` 为常量（恒为 {short_value(cv, 24)}）")
        if k == "mixed":
            shares = f.get("types") or {}
            detail = "、".join(f"{t} {pct(v)}" for t, v in shares.items())
            out.append(f"`{p}` 类型不一致：{detail}")
        if k in ("integer", "number"):
            st = f.get("stats") or {}
            if (st.get("min") or 0) < 0 and re.search(r"amount|price|qty|count|quantity|total|stock", p, re.I):
                out.append(f"`{p}` 出现负值（最小 {num(st.get('min'))}）")
        if f.get("text") and f.get("min_length") is not None and f["min_length"] < 3:
            out.append(f"`{p}` 文本长度差异较大（{f['min_length']}~{f['max_length']} 字符）")
        name = field_name(p)
        if rows >= 10 and _ID_NAME_RE.search(name) and not f.get("unique") and not f.get("distinct_capped"):
            d = f.get("distinct") or 0
            if 0 < d < rows * 0.99:
                out.append(f"`{p}` 疑似主键/编号，但 {rows} 行里只有 {d} 个不同值（不唯一）")
    if dup_rows:
        out.append(f"{dup_rows} 行记录完全重复（{pct(dup_rows / rows)}）" if rows else f"{dup_rows} 行重复")
    if meta.get("truncated"):
        out.append(f"仅分析了前 {meta.get('rows_read', 0)} 行（使用了 --max-rows 截断）")
    for note in meta.get("notes") or []:
        out.append(note)
    return out


def build_spec(records: list, meta: dict, opts: Options, columns: list[str] | None = None) -> dict:
    rng = random.Random(0x5EED)
    root = Node("$")
    for rec in records:
        if not isinstance(rec, dict):
            rec = {"value": rec}
        add_value(root, rec, opts, rng)
    if not records and columns:
        for col in columns:
            child = Node(_child_path("$", col))
            root.children[col] = child

    rows = root.obs
    schema = finalize(root, opts)
    if schema.get("kind") == "null":
        schema = {
            "path": "record", "kind": "object", "nullable": False, "null_rate": 0.0,
            "observed": 0, "children": schema.get("children") or {},
        }
    # 主键标记（仅顶层字段）
    if schema.get("kind") == "object":
        for key, f in (schema.get("children") or {}).items():
            if (
                f.get("unique")
                and rows >= 2
                and not f.get("nullable")
                and isinstance(key, str)
                and _ID_NAME_RE.search(key)
            ):
                f["role"] = "primary_key"

    flat = flatten_spec(schema)
    dup_rows = _count_duplicates(records)
    relations = find_relations(root)
    warnings = _make_warnings(flat, rows, dup_rows, meta)
    json_schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": meta.get("name") or "data",
        "type": "array",
        "items": to_json_schema(schema),
    }
    bundle = {
        "datadesc": {
            "version": VERSION,
            "generated_at": now_iso(),
            "source": meta,
            "options": {
                "max_rows": opts.max_rows,
                "sample_cap": opts.sample_cap,
                "max_enum": opts.max_enum,
            },
        },
        "dataset": {
            "rows": rows,
            "fields": len(schema.get("children") or {}) if schema.get("kind") == "object" else 1,
            "nodes": len(flat),
            "duplicate_rows": dup_rows,
            "truncated": bool(meta.get("truncated")),
            "records": "array<object>",
        },
        "schema": schema,
        "fields": flat[1:] if flat and flat[0].get("path") == "record" else flat,
        "relations": relations,
        "warnings": warnings,
        "json_schema": json_schema,
        "sample_records": [jsonable(r) for r in records[:2]],
    }
    return bundle


# ---------------------------------------------------------------------------
# 模拟数据生成
# ---------------------------------------------------------------------------

_FIRST_NAMES = ["alex", "kim", "lee", "sam", "lily", "mike", "anna", "tom", "amy", "jack"]
_CJK_POOL = "的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想已通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据处理世车技且信马终"


class MockGenerator:
    """按契约生成模拟记录（确定性：相同 seed + 相同契约 -> 相同结果）。"""

    def __init__(self, schema: dict, seed: int = 0):
        self.schema = schema
        self.rng = random.Random(seed)
        self.seen: dict[str, set] = {}

    def records(self, count: int) -> list:
        return [self.record() for _ in range(max(0, count))]

    def record(self) -> dict:
        value = self.value(self.schema, "")
        return value if isinstance(value, dict) else {"value": value}

    # -- 对外的 value ------------------------------------------------------
    def value(self, spec: dict, path: str):
        kind = spec.get("kind")
        if kind == "null":
            return None
        if spec.get("nullable") and not spec.get("unique") and spec.get("role") != "primary_key":
            rate = float(spec.get("null_rate") or 0)
            if self.rng.random() < min(rate, 0.9):
                return None
        if "constant_value" in spec:
            return jsonable(spec["constant_value"])
        if spec.get("enum"):
            return self._enum(spec)
        if spec.get("unique") or spec.get("role") == "primary_key":
            return self._unique(spec, path or spec.get("path") or "record")
        return self._gen(spec, path, kind)

    def _unique(self, spec: dict, path: str):
        seen = self.seen.setdefault(path, set())
        for _ in range(64):
            v = self._gen(spec, path, spec.get("kind"))
            if isinstance(v, (dict, list)):
                return v
            try:
                key = json.dumps(v, ensure_ascii=False, sort_keys=True)
            except TypeError:
                key = str(v)
            if key not in seen:
                seen.add(key)
                return v
        # 退化兜底：pattern 字段用顺序号补齐固定位数，保证唯一性不被随机碰撞破坏
        if spec.get("pattern") and "#" in spec["pattern"]:
            for seq in range(0, 10 ** min(spec["pattern"].count("#"), 5)):
                v = self._pattern(spec, seq=seq)
                key = json.dumps(v, ensure_ascii=False, sort_keys=True)
                if key not in seen:
                    seen.add(key)
                    return v
        v = self._gen(spec, path, spec.get("kind"))
        if isinstance(v, str):
            v = v + str(len(seen))
        return v

    def _gen(self, spec: dict, path: str, kind: str | None):
        kind = kind or spec.get("kind")
        if kind == "object":
            out = {}
            for key, child in (spec.get("children") or {}).items():
                pr = float(child.get("present_rate", 1.0))
                if pr < 1.0 and self.rng.random() > pr:
                    continue
                out[key] = self.value(child, f"{path}.{key}" if path else key)
            return out
        if kind == "array":
            lo = int(spec.get("min_items") or 0)
            hi = int(spec.get("max_items") or lo)
            hi = min(hi, lo + 4)
            count = self.rng.randint(lo, max(lo, hi))
            item_spec = spec.get("items") or {"kind": "string"}
            return [self.value(item_spec, f"{path}[]") for _ in range(count)]
        if kind in ("integer", "number"):
            return self._number(spec, kind)
        if kind == "boolean":
            st = spec.get("stats") or {}
            return self.rng.random() < float(st.get("true_rate", 0.5))
        if kind == "string":
            return self._string(spec)
        if kind == "mixed":
            shares = spec.get("types") or {}
            if shares:
                total = sum(shares.values()) or 1
                r = self.rng.random() * total
                acc = 0.0
                picked = "string"
                for t, share in shares.items():
                    acc += share
                    if r <= acc:
                        picked = t
                        break
                if picked in ("object", "array"):
                    picked = "string"
                return self._gen(spec, path, picked)
            return self._string(spec)
        return None

    def _enum(self, spec: dict):
        values = [e["value"] for e in spec.get("enum") or []]
        if not values:
            return None
        weights = [float(e.get("rate", 1.0 / len(values))) for e in spec["enum"]]
        return self.rng.choices(values, weights=weights, k=1)[0]

    def _number(self, spec: dict, kind: str):
        st = spec.get("stats") or {}
        mn = st.get("min")
        mx = st.get("max")
        if mn is None or mx is None:
            mn, mx = 0, 100
        if kind == "integer":
            lo, hi = int(round(float(mn))), int(round(float(mx)))
            if hi < lo:
                hi = lo
            return self.rng.randint(lo, hi)
        lo, hi = float(mn), float(mx)
        if hi < lo:
            hi = lo
        dec = int(st.get("decimals") or 0)
        if hi == lo:
            return round(lo, min(dec, 8))
        return round(self.rng.uniform(lo, hi), min(dec, 8))

    # -- 字符串 ------------------------------------------------------------
    def _string(self, spec: dict) -> str:
        fmt = spec.get("format")
        if fmt == "uuid":
            return self._uuid()
        if fmt == "email":
            domain = "example.com"
            for ex in spec.get("examples") or []:
                if isinstance(ex, str) and "@" in ex:
                    domain = ex.rsplit("@", 1)[1] or domain
                    break
            return f"{self.rng.choice(_FIRST_NAMES)}{self.rng.randint(1, 9999)}@{domain}"
        if fmt == "url":
            return "https://example.com/" + "".join(self.rng.choice(string.ascii_lowercase) for _ in range(8))
        if fmt == "ipv4":
            return ".".join(str(self.rng.randint(1, 254)) for _ in range(4))
        if fmt == "ipv6":
            return ":".join(f"{self.rng.randrange(65536):04x}" for _ in range(8))
        if fmt == "phone_cn":
            return "1" + self.rng.choice("3456789") + "".join(self.rng.choice(string.digits) for _ in range(9))
        if fmt == "credit_code":
            pool = "0123456789ABCDEFGHJKLMNPQRTUWXY"
            out = ["9", self.rng.choice("123456789")]
            out += [self.rng.choice(string.digits) for _ in range(6)]
            out += [self.rng.choice(pool) for _ in range(9)]
            out.append(self.rng.choice("ABCDEFGHJKLMNPQRTUWXY"))
            return "".join(out)
        if fmt == "percent":
            return f"{self.rng.uniform(0, 100):.1f}%"
        if fmt == "currency":
            symbol = "¥"
            for ex in spec.get("examples") or []:
                if isinstance(ex, str) and ex[:1] in "¥$€£￥":
                    symbol = ex[:1]
                    break
            return f"{symbol}{self.rng.uniform(0, 9999):.2f}"
        if fmt == "bool_str":
            cn = any(isinstance(ex, str) and ex.strip() in ("是", "否") for ex in spec.get("examples") or [])
            if cn:
                return self.rng.choice(["是", "否"])
            return self.rng.choice(["true", "false"])
        if fmt == "int_str":
            n = spec.get("max_length") or 0
            if spec.get("min_length") == n and 1 <= n <= 18:
                lo = 10 ** (n - 1) if n > 1 else 0
                return str(self.rng.randint(lo, 10 ** n - 1))
            return str(self.rng.randint(0, 100000))
        if fmt == "float_str":
            return f"{self.rng.uniform(0, 1000):.2f}"
        if fmt in ("date", "datetime", "time"):
            return self._temporal(spec, fmt)
        if fmt == "version":
            parts_n = 3
            match = [re.fullmatch(r"\d+(?:\.\d+)+", s) for s in spec.get("examples") or [] if isinstance(s, str)]
            counts = [len(m.group(0).split(".")) for m in match if m]
            if counts:
                parts_n = Counter(counts).most_common(1)[0][0]
            parts = [str(self.rng.randint(1, 9))]
            parts += [str(self.rng.randint(0, 9)) for _ in range(max(1, parts_n - 1))]
            return ".".join(parts)
        if spec.get("pattern"):
            return self._pattern(spec)
        return self._text(spec)

    def _uuid(self) -> str:
        hexes = [f"{self.rng.getrandbits(32):08x}" for _ in range(4)]
        tail = f"{self.rng.getrandbits(48):012x}"
        return f"{hexes[0]}-{hexes[1][:4]}-4{hexes[1][4:7]}-a{hexes[2][:3]}-{tail}"

    def _pattern(self, spec: dict, seq: int | None = None) -> str:
        mask = spec.get("pattern") or ""
        pre = str(spec.get("prefix") or "")
        suf = str(spec.get("suffix") or "")
        out = []
        seq_digits = None
        if seq is not None:
            seq_digits = str(int(seq)).rjust(mask.count("#"), "0")[-mask.count("#"):]
        di = 0
        for ch in mask:
            if ch == "#":
                if seq_digits is not None:
                    out.append(seq_digits[di])
                    di += 1
                else:
                    out.append(self.rng.choice(string.digits))
            elif ch == "A":
                out.append(self.rng.choice(string.ascii_uppercase))
            elif ch == "a":
                out.append(self.rng.choice(string.ascii_lowercase))
            else:
                out.append(ch)
        if pre:
            for i, ch in enumerate(pre[: len(out)]):
                out[i] = ch
        if suf and len(pre) + len(suf) < len(out):
            for j, ch in enumerate(reversed(suf)):
                out[len(out) - 1 - j] = ch
        return "".join(out)

    def _text(self, spec: dict) -> str:
        lo = max(1, int(spec.get("min_length") or 4))
        hi = int(spec.get("max_length") or max(lo, 12))
        hi = min(max(lo, hi), 40)
        length = self.rng.randint(lo, hi)
        pool = self._char_pool(spec)
        return "".join(self.rng.choice(pool) for _ in range(length))

    def _char_pool(self, spec: dict) -> str:
        chars = [str(ex) for ex in spec.get("examples") or [] if isinstance(ex, str)]
        joined = "".join(chars)
        cjk = {ch for ch in joined if "\u4e00" <= ch <= "\u9fff"}
        cjk_chars = "".join(sorted(cjk))
        if len(cjk_chars) >= 5:
            return cjk_chars
        if len(joined) >= 5 and any("\u4e00" <= ch <= "\u9fff" for ch in joined):
            return _CJK_POOL
        return string.ascii_lowercase

    def _range_dts(self, spec: dict):
        rng = spec.get("range") or []
        if len(rng) == 2:
            a, b = parse_dt(str(rng[0])), parse_dt(str(rng[1]))
            if a is not None and b is not None and b >= a:
                return a, b
        end = datetime.now().replace(microsecond=0)
        return end - timedelta(days=365), end

    def _temporal(self, spec: dict, fmt: str) -> str:
        a, b = self._range_dts(spec)
        span = int((b - a).total_seconds())
        span = max(span, 1)
        t = a + timedelta(seconds=self.rng.randrange(span + 1))
        style = spec.get("style") or "iso"
        if fmt == "time":
            return t.strftime("%H:%M:%S")
        if fmt == "date":
            if style == "slash":
                return t.strftime("%Y/%m/%d")
            if style == "dot":
                return t.strftime("%Y.%m.%d")
            return t.strftime("%Y-%m-%d")
        if style == "slash":
            return t.strftime("%Y/%m/%d %H:%M:%S")
        if style == "space":
            return t.strftime("%Y-%m-%d %H:%M:%S")
        if style == "iso_z":
            return t.strftime("%Y-%m-%dT%H:%M:%SZ")
        return t.strftime("%Y-%m-%dT%H:%M:%S")


# ---------------------------------------------------------------------------
# 渲染：Markdown
# ---------------------------------------------------------------------------

def type_label(f: dict) -> str:
    kind = f.get("kind") or "unknown"
    if f.get("text"):
        return "text"
    if kind == "mixed":
        return "mixed"
    label = kind
    if f.get("format"):
        label += "·" + str(f["format"])
    return label


def _code(text: str) -> str:
    text = str(text)
    if "`" in text:
        return "`" + text.replace("`", "'") + "`"
    return f"`{text}`"


def _len_text(f: dict) -> str:
    lo, hi = f.get("min_length"), f.get("max_length")
    if lo is not None and hi is not None:
        return str(lo) if lo == hi else f"{lo}~{hi}"
    return "?"


def field_summary(f: dict) -> str:
    kind = f.get("kind")
    if kind == "null":
        return "全空"
    if f.get("constant"):
        return "常量 " + short_value(f.get("constant_value"), 20)
    if kind == "mixed":
        types = f.get("types") or {}
        parts = [f"{t} {pct(share)}" for t, share in
                 sorted(types.items(), key=lambda kv: -kv[1])[:3]]
        return "类型混合（" + "、".join(parts) + "）"
    if f.get("enum"):
        vals = ", ".join(short_value(e["value"], 14) for e in f["enum"][:4])
        more = "…" if len(f["enum"]) > 4 else ""
        return f"枚举 {vals}{more}"
    if f.get("pattern"):
        return "模式 " + _code(f["pattern"])
    if f.get("format"):
        rng = f.get("range")
        if rng and len(rng) == 2:
            return f"{f['format']} {rng[0]} ~ {rng[1]}"
        return str(f["format"])
    if kind in ("integer", "number"):
        st = f.get("stats") or {}
        txt = f"{num(st.get('min'))} ~ {num(st.get('max'))}"
        if st.get("decimals"):
            txt += f"（{st['decimals']} 位小数）"
        return txt
    if kind == "string":
        return f"长度 {_len_text(f)}"
    if kind == "object":
        return f"{f.get('keys', 0)} 个键"
    if kind == "array":
        lo, hi = f.get("min_items"), f.get("max_items")
        txt = f"{lo}" if lo == hi else f"{lo}~{hi}"
        ik = f.get("items_kind")
        return f"{txt} 项" + (f"（{ik}）" if ik else "")
    if kind == "boolean":
        st = f.get("stats") or {}
        return f"true {pct(st.get('true_rate', 0))}"
    return ""


def _md_cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _mock_rule_text(f: dict) -> str:
    if f.get("constant"):
        return f"固定值 {short_value(f.get('constant_value'), 24)}"
    if f.get("kind") == "mixed":
        types = f.get("types") or {}
        parts = [f"{t} {pct(share)}" for t, share in
                 sorted(types.items(), key=lambda kv: -kv[1])[:3]]
        return "按类型比例随机：" + "、".join(parts)
    if f.get("enum"):
        parts = [f"{short_value(e['value'], 16)} {pct(e['rate'])}" for e in f["enum"][:8]]
        return "按权重随机：" + "、".join(parts)
    fmt = f.get("format")
    if fmt:
        mapping = {
            "uuid": "随机 UUID", "email": "随机邮箱", "url": "随机 URL",
            "ipv4": "随机 IPv4", "ipv6": "随机 IPv6", "phone_cn": "随机手机号",
            "credit_code": "随机统一社会信用代码",
            "percent": "0~100% 的百分比", "currency": "随机金额（2 位小数）",
            "int_str": "随机整数字符串", "float_str": "随机小数字符串",
            "bool_str": "true/false 字符串", "version": "随机版本号",
        }
        if fmt in mapping:
            return mapping[fmt]
        if fmt in ("date", "datetime", "time") and f.get("range"):
            return f"{fmt}，区间 {f['range'][0]} ~ {f['range'][1]}"
        return str(fmt)
    if f.get("pattern"):
        pre = f.get("prefix") or ""
        return (f"按模式 {f['pattern']} 随机" + (f"（固定前缀 {pre}）" if pre else "")
                + "（#=数字，A=大写字母，a=小写字母）")
    if f.get("kind") in ("integer", "number"):
        st = f.get("stats") or {}
        dec = int(st.get("decimals") or 0)
        if f["kind"] == "integer":
            return f"{num(st.get('min'))} ~ {num(st.get('max'))} 的整数"
        return f"{num(st.get('min'))} ~ {num(st.get('max'))} 的数值" + (f"，保留 {dec} 位小数" if dec else "")
    if f.get("kind") == "string":
        return f"长度 {_len_text(f)} 的文本"
    if f.get("kind") == "array":
        return f"数组，{f.get('min_items')}~{f.get('max_items')} 项"
    if f.get("kind") == "object":
        return "嵌套对象"
    return ""


def schema_tree_text(schema: dict) -> str:
    lines: list[str] = []

    def label(n: dict, name: str) -> str:
        k = n.get("kind")
        s = f"{name}: {k}"
        if k == "array":
            item_kind = (n.get("items") or {}).get("kind", "any")
            s += f"<{item_kind}>（{n.get('min_items')}~{n.get('max_items')} 项）"
        elif k == "object":
            s += f"（{len(n.get('children') or {})} 个键）"
        if n.get("enum"):
            s += " 枚举"
        if n.get("format"):
            s += f" · {n['format']}"
        if n.get("nullable"):
            s += " ?"
        return s

    def walk(n: dict, name: str, prefix: str, is_last: bool):
        lines.append(prefix + ("└─ " if is_last else "├─ ") + label(n, name))
        kids: list[tuple[str, dict]] = list((n.get("children") or {}).items())
        if n.get("items"):
            kids.append(("[]", n["items"]))
        for i, (k, c) in enumerate(kids):
            walk(c, k, prefix + ("   " if is_last else "│  "), i == len(kids) - 1)

    lines.append("record: object")
    kids = list((schema.get("children") or {}).items())
    for i, (k, c) in enumerate(kids):
        walk(c, k, "", i == len(kids) - 1)
    return "\n".join(lines)


def _has_nesting(schema: dict) -> bool:
    for child in (schema.get("children") or {}).values():
        if child.get("kind") in ("object", "array") or child.get("children") or child.get("items"):
            return True
    return False


def render_markdown(bundle: dict, opts: Options) -> str:
    meta = bundle["datadesc"]["source"]
    ds = bundle["dataset"]
    schema = bundle["schema"]
    fields = bundle["fields"]
    lines: list[str] = []

    lines.append(f"# 数据描述 · {meta.get('name')}")
    lines.append("")
    lines.append(f"- 生成: datadesc {VERSION} · {bundle['datadesc']['generated_at']}")
    fmt = meta.get("format") or "?"
    detail = fmt
    if fmt == "csv" and meta.get("delimiter"):
        delim = meta["delimiter"]
        shown = {"\t": "制表符", ";": "分号", "|": "竖线"}.get(delim, f'"{delim}"')
        if delim == "\t":
            detail = "tsv"
        detail += f"（分隔符 {shown}"
        if meta.get("encoding"):
            detail += f"，编码 {meta['encoding']}"
        detail += "）"
    elif meta.get("encoding"):
        detail += f"（编码 {meta['encoding']}）"
    extra = ""
    if meta.get("sheet"):
        extra = f"，工作表 {meta['sheet']}"
    lines.append(f"- 来源: {_code(meta.get('name') or '')} · {detail}{extra} · {ds['rows']:,} 行 × {ds['fields']} 字段")
    lines.append("- 记录模型: 数组<对象>（每行一条记录，等价于 JSONL）")
    if meta.get("unwrapped"):
        lines.append(f"- 解包: 数据实际来自顶层字段 {_code(str(meta['unwrapped']))}")

    pk = next((f for f in fields if f.get("role") == "primary_key"), None)
    uniq = [f["path"] for f in fields if f.get("unique") and f.get("role") != "primary_key"][:4]
    if pk:
        lines.append(f"- 主键候选: {_code(pk['path'])}（唯一、非空）")
    if uniq:
        lines.append("- 样本内无重复: " + "、".join(_code(p) for p in uniq))
    tr = next((f for f in fields if f.get("range")), None)
    if tr:
        lines.append(f"- 时间范围: {_code(tr['path'])} {tr['range'][0]} ~ {tr['range'][1]}")
    nullable_n = sum(1 for f in fields if f.get("nullable"))
    const_n = sum(1 for f in fields if f.get("constant"))
    quality = [f"{nullable_n} 个字段可空", f"{const_n} 个常量字段"]
    if ds.get("duplicate_rows"):
        quality.append(f"{ds['duplicate_rows']} 行完全重复")
    lines.append("- 数据质量: " + "；".join(quality))
    lines.append("")

    # 字段总览
    lines.append("## 字段总览")
    lines.append("")
    lines.append("| 字段 | 类型 | 空值 | 唯一 | 摘要 | 示例 |")
    lines.append("|---|---|---|---|---|---|")
    limit = 300
    for f in fields[:limit]:
        null_txt = pct(f.get("null_rate")) if f.get("nullable") else "—"
        uniq_txt = "是" if f.get("unique") else ("常量" if f.get("constant") else "—")
        ex = ""
        if f.get("examples"):
            ex = _code(short_value(f["examples"][0], 32))
        elif f.get("enum"):
            ex = _code(short_value(f["enum"][0]["value"], 32))
        lines.append(
            f"| {_md_cell(_code(f['path']))} | {_md_cell(type_label(f))} | {null_txt} | {uniq_txt} "
            f"| {_md_cell(field_summary(f))} | {_md_cell(ex)} |"
        )
    if len(fields) > limit:
        lines.append(f"| … | 其余 {len(fields) - limit} 个字段省略 | | | | |")
    lines.append("")

    # 字段详情
    if not opts.compact:
        leaves = [f for f in fields if f.get("kind") not in ("object", "array", "null")]
        if leaves:
            lines.append("## 字段详情")
            lines.append("")
            for f in leaves[:60]:
                tags = [type_label(f)]
                tags.append("可空" if f.get("nullable") else "非空")
                if f.get("role") == "primary_key":
                    tags.append("主键")
                elif f.get("unique"):
                    tags.append("唯一")
                if f.get("constant"):
                    tags.append("常量")
                lines.append(f"### {_code(f['path'])} · " + " · ".join(tags))
                if f.get("nullable"):
                    miss = f.get("missing") or 0
                    lines.append(f"- 缺失: {pct(f.get('null_rate'))}" + (f"（{miss:,} 条缺字段）" if miss else ""))
                if f.get("enum"):
                    parts = [f"{short_value(e['value'], 24)} {pct(e['rate'])}" for e in f["enum"]]
                    lines.append("- 枚举: " + "、".join(parts))
                if f.get("pattern"):
                    lines.append(f"- 模式: {_code(f['pattern'])}（#=数字，A=大写字母，a=小写字母）")
                if f.get("format"):
                    txt = f"- 格式: {f['format']}"
                    if f.get("range"):
                        txt += f"，范围 {f['range'][0]} ~ {f['range'][1]}"
                    lines.append(txt)
                if f.get("kind") in ("integer", "number") and f.get("stats"):
                    st = f["stats"]
                    txt = f"- 范围: {num(st.get('min'))} ~ {num(st.get('max'))}"
                    if st.get("mean") is not None:
                        txt += f"（均值 {num(st['mean'])}，标准差 {num(st.get('std'))}）"
                    lines.append(txt)
                    if st.get("p50") is not None:
                        lines.append(
                            f"- 分位: p25 {num(st.get('p25'))} / p50 {num(st.get('p50'))} / p75 {num(st.get('p75'))}"
                        )
                    if st.get("decimals"):
                        lines.append(f"- 精度: {st['decimals']} 位小数")
                if f.get("kind") == "string" and not f.get("format") and not f.get("pattern"):
                    lines.append(f"- 长度: {f.get('min_length')} ~ {f.get('max_length')}")
                if f.get("examples"):
                    lines.append("- 示例: " + "、".join(_code(short_value(v, 40)) for v in f["examples"][:4]))
                rule = _mock_rule_text(f)
                if rule:
                    lines.append(f"- 生成: {rule}")
                if f.get("hint"):
                    lines.append(f"- 语义: {f['hint']}")
                lines.append("")
            if len(leaves) > 60:
                lines.append(f"（其余 {len(leaves) - 60} 个字段见 JSON Schema）")
                lines.append("")

    # 嵌套结构
    if not opts.compact and _has_nesting(schema):
        lines.append("## 嵌套结构")
        lines.append("")
        lines.append("```text")
        lines.append(schema_tree_text(schema))
        lines.append("```")
        lines.append("")

    # 关系
    if bundle.get("relations"):
        lines.append("## 关系与约束")
        lines.append("")
        for r in bundle["relations"]:
            lines.append(f"- {r['note']}（覆盖 {pct(r.get('coverage', 1))}）")
        lines.append("")

    # 质量
    if bundle.get("warnings"):
        lines.append("## 数据质量提示")
        lines.append("")
        for w in bundle["warnings"]:
            lines.append(f"- {w}")
        lines.append("")

    # 原始样例
    if not opts.compact and bundle.get("sample_records"):
        lines.append("## 原始样例")
        lines.append("")
        for rec in bundle["sample_records"]:
            lines.append("```json")
            txt = json.dumps(rec, ensure_ascii=False, indent=1)
            if txt.count("\n") > 40:
                txt = "\n".join(txt.splitlines()[:40]) + "\n…"
            lines.append(txt)
            lines.append("```")
        lines.append("")

    # Schema
    if not opts.compact:
        lines.append("## 数据契约（JSON Schema）")
        lines.append("")
        lines.append("```json")
        lines.append(json.dumps(bundle["json_schema"], ensure_ascii=False, indent=1))
        lines.append("```")
        lines.append("")

    # 给 AI 的提示
    lines.append("## 给 AI 的生成提示（可直接粘贴）")
    lines.append("")
    lines.append("```text")
    lines.append(render_prompt(bundle))
    lines.append("```")
    lines.append("")

    # 预览
    if opts.preview and not opts.compact:
        try:
            samples = MockGenerator(schema, seed=0).records(opts.preview)
        except Exception:  # pragma: no cover - 防御
            samples = []
        if samples:
            lines.append(f"## 模拟数据示例（按本契约自动生成 {len(samples)} 条）")
            lines.append("")
            lines.append("```json")
            for rec in samples:
                lines.append(json.dumps(rec, ensure_ascii=False))
            lines.append("```")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


# ---------------------------------------------------------------------------
# 渲染：给 AI 的提示词
# ---------------------------------------------------------------------------

def _prompt_field_line(f: dict) -> str:
    parts = [_code(f["path"]), str(f.get("kind"))]
    parts.append(f"可空 {pct(f.get('null_rate'))}" if f.get("nullable") else "非空")
    if f.get("role") == "primary_key":
        parts.append("主键")
    elif f.get("unique"):
        parts.append("唯一")
    if f.get("kind") == "mixed" and f.get("types"):
        parts.append("混合比例 " + "、".join(
            f"{t} {pct(s)}" for t, s in sorted(f["types"].items(), key=lambda kv: -kv[1])[:3]))
    if f.get("constant"):
        parts.append("常量 " + short_value(f.get("constant_value"), 20))
    elif f.get("enum"):
        vals = ", ".join(short_value(e["value"], 16) for e in f["enum"])
        parts.append("枚举{" + vals + "}")
    elif f.get("pattern"):
        parts.append("模式 " + f["pattern"])
    elif f.get("format"):
        txt = f"格式 {f['format']}"
        if f.get("range"):
            txt += f" {f['range'][0]}~{f['range'][1]}"
        parts.append(txt)
    elif f.get("kind") in ("integer", "number") and f.get("stats"):
        st = f["stats"]
        txt = f"范围 {num(st.get('min'))}~{num(st.get('max'))}"
        if st.get("decimals"):
            txt += f"，{st['decimals']} 位小数"
        parts.append(txt)
    elif f.get("kind") == "string":
        parts.append(f"长度 {_len_text(f)}")
    if f.get("examples"):
        parts.append("例 " + short_value(f["examples"][0], 30))
    return "- " + " | ".join(parts)


def render_prompt(bundle: dict) -> str:
    meta = bundle["datadesc"]["source"]
    ds = bundle["dataset"]
    fields = bundle["fields"]
    leaves = [f for f in fields if f.get("kind") not in ("object", "array", "null")]
    lines: list[str] = []
    lines.append("你正在基于一份真实数据的结构描述，开发数据处理工具，并生成可用于测试的模拟数据。")
    lines.append("")
    lines.append(
        f"数据源：{meta.get('name')}，{ds['rows']:,} 条记录，{ds['fields']} 个字段，"
        "每条记录是一个 JSON 对象（数组<对象>，可直接用 JSONL 表示）。"
    )
    lines.append("")
    lines.append("字段契约（字段名 / 类型 / 约束 / 示例）：")
    shown = leaves[:80]
    for f in shown:
        lines.append(_prompt_field_line(f))
    if len(leaves) > len(shown):
        lines.append(f"- … 其余 {len(leaves) - len(shown)} 个字段见 JSON Schema")
    lines.append("")
    lines.append("硬约束：")
    n = 0

    def add_rule(text: str) -> None:
        nonlocal n
        n += 1
        lines.append(f"{n}. {text}")

    add_rule("字段名、类型、嵌套层级必须与契约完全一致，不得新增契约外字段；对象字段不要随意省略。")
    required = [f["path"] for f in leaves if f.get("present_rate", 1) >= 0.999 and not f.get("nullable")][:20]
    if required:
        add_rule("必填：" + "、".join(_code(p) for p in required) + "。")
    nullable = [f for f in leaves if f.get("nullable") and (f.get("null_rate") or 0) > 0]
    if nullable:
        desc = "、".join(f"{_code(f['path'])} {pct(f['null_rate'])}" for f in nullable[:12])
        add_rule("可空字段按观测缺失率留空（缺失率表示真实空缺比例）：" + desc + "。")
    uniques = [f for f in leaves if f.get("unique")]
    if uniques:
        strong = [f for f in uniques
                  if f.get("role") == "primary_key" or _ID_NAME_RE.search(field_name(f.get("path") or ""))]
        weak = [f for f in uniques if f not in strong]
        if strong:
            add_rule("以下字段每个值必须唯一：" + "、".join(_code(f["path"]) for f in strong[:12]) + "。")
        if weak:
            add_rule("以下字段在样本内恰好无重复（不必强制，但生成时尽量分散）："
                     + "、".join(_code(f["path"]) for f in weak[:12]) + "。")
    enums = [f for f in leaves if f.get("enum")]
    if enums:
        add_rule("枚举只能取契约给出的值：" + "；".join(
            f"{_code(f['path'])} ∈ {{{', '.join(str(e['value']) for e in f['enum'])}}}" for f in enums[:8]
        ) + "。")
    if bundle.get("relations"):
        add_rule("引用/同域关系必须保持：" + "；".join(r["note"] for r in bundle["relations"][:6]) + "。")
    lines.append("")
    lines.append("生成要求：")
    lines.append("- 输出 JSONL（UTF-8，每行一条记录）；数量按调用方要求。")
    lines.append("- 数值遵守给定范围与小数位；日期时间落在给定区间内；字符串遵守模式/格式/长度。")
    lines.append("- 主键、唯一字段不得重复；可空字段可随机留空，但不要全空或全满。")
    lines.append("- 嵌套数组长度保持在契约给出的区间内，元素结构保持一致。")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 渲染：JSON / Schema
# ---------------------------------------------------------------------------

def render_json(bundle: dict, opts: Options) -> str:
    data = dict(bundle)
    data["prompt"] = render_prompt(bundle)
    if opts.preview:
        try:
            data["mock_preview"] = MockGenerator(bundle["schema"], seed=0).records(min(opts.preview, 5))
        except Exception:  # pragma: no cover - 防御
            pass
    return json.dumps(data, ensure_ascii=False, indent=2)


def render_schema(bundle: dict) -> str:
    return json.dumps(bundle["json_schema"], ensure_ascii=False, indent=2)


def render_output(bundle: dict, fmt: str, opts: Options) -> str:
    if fmt == "json":
        return render_json(bundle, opts)
    if fmt == "schema":
        return render_schema(bundle)
    if fmt == "prompt":
        return render_prompt(bundle)
    return render_markdown(bundle, opts)


# ---------------------------------------------------------------------------
# 校验模拟数据是否符合契约
# ---------------------------------------------------------------------------

def validate_records(schema: dict, records: list, max_report: int = 10) -> dict:
    issues: Counter = Counter()
    samples: dict[tuple[str, str], tuple[str, str]] = {}
    uniq: dict[str, set] = {}

    def fail(path: str, rule: str, msg: str, value) -> None:
        key = (path, rule)
        issues[key] += 1
        if key not in samples:
            samples[key] = (msg, short_value(value, 60))

    def check(spec: dict, value, path: str) -> None:
        kind = spec.get("kind")
        if value is None:
            if not spec.get("nullable") and float(spec.get("present_rate", 1.0)) >= 0.999:
                fail(path, "null", "出现空值（契约要求非空）", value)
            return
        if spec.get("enum"):
            allowed = [e.get("value") for e in spec["enum"]]
            if value not in allowed:
                fail(path, "enum", "取值不在枚举内", value)
        if kind == "object":
            if not isinstance(value, dict):
                fail(path, "type", "应为对象", value)
                return
            for key, child in (spec.get("children") or {}).items():
                child_path = f"{path}.{key}"
                if key in value:
                    check(child, value[key], child_path)
                elif float(child.get("present_rate", 1.0)) >= 0.999 and not child.get("nullable"):
                    fail(child_path, "missing", "缺少必填字段", None)
        elif kind == "array":
            if not isinstance(value, list):
                fail(path, "type", "应为数组", value)
                return
            lo = int(spec.get("min_items") or 0)
            hi = spec.get("max_items")
            if len(value) < lo:
                fail(path, "length", f"数组长度 < {lo}", len(value))
            elif hi is not None and len(value) > int(hi):
                fail(path, "length", f"数组长度 > {hi}", len(value))
            item_spec = spec.get("items") or {}
            for item in value:
                check(item_spec, item, path + "[]")
        elif kind == "string":
            if not isinstance(value, str):
                fail(path, "type", "应为字符串", value)
                return
            if spec.get("min_length") is not None and len(value) < int(spec["min_length"]):
                fail(path, "length", f"长度 < {spec['min_length']}", value)
            if spec.get("max_length") is not None and len(value) > int(spec["max_length"]):
                fail(path, "length", f"长度 > {spec['max_length']}", value)
            if spec.get("pattern") and not re.match(mask_to_regex(spec["pattern"]), value):
                fail(path, "pattern", "不符合模式", value)
            if spec.get("format") in ("date", "datetime") and spec.get("range"):
                dt = parse_dt(value)
                a, b = parse_dt(str(spec["range"][0])), parse_dt(str(spec["range"][1]))
                if dt is not None and a is not None and b is not None and not (a <= dt <= b):
                    fail(path, "range", "日期超出范围", value)
        elif kind == "integer":
            if isinstance(value, bool) or not isinstance(value, int):
                fail(path, "type", "应为整数", value)
        elif kind == "number":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                fail(path, "type", "应为数值", value)
        elif kind == "boolean":
            if not isinstance(value, bool):
                fail(path, "type", "应为布尔值", value)
        elif kind == "mixed":
            expected = set((spec.get("types") or {}).keys())
            actual = type_of(value)
            if expected and actual not in expected:
                fail(path, "type", "类型不在允许集合内", value)
        elif kind == "null":
            fail(path, "type", "契约中该字段恒为空", value)

        if spec.get("unique") or spec.get("role") == "primary_key":
            try:
                key = json.dumps(value, sort_keys=True, ensure_ascii=False, default=str)
            except TypeError:
                key = str(value)
            bucket = uniq.setdefault(path, set())
            if key in bucket:
                fail(path, "unique", "值重复（契约要求唯一）", value)
            else:
                bucket.add(key)

    for rec in records:
        if not isinstance(rec, dict):
            fail("record", "type", "记录应为对象", rec)
            continue
        check(schema, rec, "record")

    total = sum(issues.values())
    detail = []
    for (path, rule), cnt in issues.most_common(max_report):
        msg, sample = samples[(path, rule)]
        detail.append({
            "path": path, "rule": rule, "count": cnt, "message": msg, "sample": sample,
        })
    return {
        "rows": len(records),
        "ok": total == 0,
        "issues": total,
        "kinds": [{"path": p, "rule": r, "count": c} for (p, r), c in issues.most_common(50)],
        "top": detail,
        "fields_with_issues": len({p for p, _ in issues}),
    }


def _format_validate_report(result: dict, source_name: str, data_name: str) -> str:
    lines = [f"校验: {data_name}（{result['rows']} 条记录）  ←  契约: {source_name}"]
    if result["ok"]:
        lines.append("结果: 通过 ✓（0 处违规）")
        return "\n".join(lines)
    lines.append(f"结果: 失败 ✗（{result['issues']} 处违规，涉及 {result['fields_with_issues']} 个字段）")
    lines.append("")
    for item in result["top"]:
        lines.append(
            f"- `{item['path']}` · {item['message']} · {item['count']} 处"
            + (f"（例 {item['sample']}）" if item.get("sample") else "")
        )
    if result["issues"] > sum(i["count"] for i in result["top"]):
        lines.append(f"- … 其余 {result['issues'] - sum(i['count'] for i in result['top'])} 处省略")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 输出与 CLI
# ---------------------------------------------------------------------------

def _write_text(text: str, out: str | None) -> None:
    if out:
        parent = Path(out).parent
        if str(parent) and not parent.exists():
            parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
        sys.stdout.flush()


def _init_stdout() -> None:
    """输出被重定向（管道/文件）时强制 UTF-8；真实控制台交给系统处理。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            if not stream.isatty():
                stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except Exception:
            pass


def _infer_out_format(path: str | None) -> str | None:
    if not path:
        return None
    ext = Path(path).suffix.lower()
    return {".json": "json", ".jsonl": "jsonl", ".ndjson": "jsonl", ".csv": "csv"}.get(ext)


def serialize_records(records: list, fmt: str) -> str:
    if fmt == "json":
        return json.dumps(records, ensure_ascii=False, indent=2) + "\n"
    if fmt == "csv":
        for rec in records:
            if not isinstance(rec, dict):
                raise DatadescError("CSV 输出要求记录是对象")
            for v in rec.values():
                if isinstance(v, (dict, list)):
                    raise DatadescError(
                        "记录包含嵌套字段，无法写成 CSV；请改用 --format jsonl 或 --format json"
                    )
        if not records:
            return ""
        header = list(records[0].keys())
        buf = io.StringIO()
        writer = _csv.DictWriter(buf, fieldnames=header, restval="", extrasaction="ignore")
        writer.writeheader()
        for rec in records:
            writer.writerow({k: ("" if v is None else v) for k, v in rec.items()})
        return buf.getvalue()
    out = [json.dumps(rec, ensure_ascii=False) for rec in records]
    return "\n".join(out) + ("\n" if out else "")


def _add_input_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--max-rows", type=int, default=50000, help="最多分析的行数，0 表示全部（默认 50000）")
    p.add_argument("--delimiter", default=None, help="CSV 分隔符（默认自动嗅探）")
    p.add_argument("--encoding", default=None, help="文本编码（默认自动检测 utf-8 / gb18030）")
    p.add_argument("--no-header", dest="has_header", action="store_false", help="CSV/TSV 无表头")
    p.add_argument("--input-format", choices=["csv", "tsv", "json", "jsonl"], default=None)
    p.add_argument("--sheet", default=None, help="XLSX 工作表名（默认第一个）")


def _add_profile_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("input", help="数据文件路径，或 - 表示从 stdin 读取")
    p.add_argument("-f", "--format", choices=["md", "json", "schema", "prompt"], default="md",
                   help="输出格式：md（默认，给 AI 读）/ json（机读契约）/ schema（JSON Schema）/ prompt（只要提示词）")
    p.add_argument("-o", "--out", default=None, help="输出文件（默认 stdout）")
    p.add_argument("--sample-cap", type=int, default=5000, help="每字段样本上限（影响分位数精度）")
    p.add_argument("--max-distinct", type=int, default=5000, help="每字段去重上限")
    p.add_argument("--max-enum", type=int, default=12, help="判定为枚举的最大基数")
    p.add_argument("--max-examples", type=int, default=3, help="描述中展示的示例数")
    p.add_argument("--preview", type=int, default=2, help="附带生成几条模拟样例（0 关闭）")
    p.add_argument("--compact", action="store_true", help="精简输出（省 token）")
    _add_input_args(p)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="datadesc",
        description="把数据变成给 AI 看的结构描述（数据契约），并生成/校验模拟数据。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "示例:\n"
            "  python datadesc.py profile orders.csv\n"
            "  python datadesc.py orders.jsonl --compact\n"
            "  python datadesc.py data.csv -f json -o spec.json\n"
            "  python datadesc.py mock orders.csv -n 20 -o mock.jsonl\n"
            "  python datadesc.py validate mock.jsonl --source orders.csv\n"
        ),
    )
    parser.add_argument("--version", action="version", version=f"datadesc {VERSION}")
    sub = parser.add_subparsers(dest="cmd")

    p = sub.add_parser("profile", aliases=["describe", "desc"], help="分析数据并输出描述")
    _add_profile_args(p)

    m = sub.add_parser("mock", help="按数据/契约生成模拟数据")
    m.add_argument("input", nargs="?", help="数据文件路径（可省略，配合 --spec）")
    m.add_argument("-n", "--count", type=int, default=10, help="生成条数（默认 10）")
    m.add_argument("--seed", type=int, default=0, help="随机种子（默认 0，结果可复现）")
    m.add_argument("--spec", default=None, help="直接使用已保存的 JSON 契约（profile -f json 的输出）")
    m.add_argument("-o", "--out", default=None, help="输出文件（默认 stdout）")
    m.add_argument("-f", "--format", choices=["jsonl", "json", "csv"], default=None, help="输出格式")
    _add_input_args(m)

    v = sub.add_parser("validate", help="校验数据是否符合契约")
    v.add_argument("data", help="待校验的数据（JSON/JSONL/CSV）")
    v.add_argument("--source", default=None, help="真实数据文件（现场推断契约）")
    v.add_argument("--spec", default=None, help="已保存的 JSON 契约")
    v.add_argument("--max-report", type=int, default=10, help="最多展示多少类问题")
    v.add_argument("--json", action="store_true", help="以 JSON 输出校验结果")
    _add_input_args(v)
    return parser


def cmd_profile(args) -> int:
    opts = Options.from_args(args)
    if opts.input_format == "tsv":
        opts.input_format = "csv"
        opts.delimiter = opts.delimiter or "\t"
    records, meta, columns = load_any(args.input, opts)
    bundle = build_spec(records, meta, opts, columns)
    text = render_output(bundle, args.format, opts)
    _write_text(text, args.out)
    return 0


def cmd_mock(args) -> int:
    opts = Options.from_args(args)
    if opts.input_format == "tsv":
        opts.input_format = "csv"
        opts.delimiter = opts.delimiter or "\t"
    if args.spec:
        try:
            data = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise DatadescError(f"无法读取契约文件 {args.spec}: {exc}") from exc
        schema = data.get("schema") or data
        source_name = args.spec
    else:
        if not args.input:
            raise DatadescError("mock 需要数据文件，或用 --spec 指定契约文件")
        records, meta, columns = load_any(args.input, opts)
        bundle = build_spec(records, meta, opts, columns)
        schema = bundle["schema"]
        source_name = args.input
    gen = MockGenerator(schema, seed=args.seed)
    out_records = gen.records(args.count)
    fmt = args.format or _infer_out_format(args.out) or "jsonl"
    text = serialize_records(out_records, fmt)
    _write_text(text, args.out)
    if args.out:
        print(f"已生成 {len(out_records)} 条模拟数据 → {args.out}（契约: {source_name}）", file=sys.stderr)
    return 0


def cmd_validate(args) -> int:
    opts = Options.from_args(args)
    if args.spec:
        try:
            data = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise DatadescError(f"无法读取契约文件 {args.spec}: {exc}") from exc
        schema = data.get("schema") or data
        source_name = args.spec
    elif args.source:
        records, meta, columns = load_any(args.source, opts)
        bundle = build_spec(records, meta, opts, columns)
        schema = bundle["schema"]
        source_name = args.source
    else:
        raise DatadescError("validate 需要 --source（真实数据）或 --spec（已保存契约）之一")
    records, meta, _ = load_any(args.data, opts)
    result = validate_records(schema, records, max_report=args.max_report)
    if args.json:
        _write_text(json.dumps(result, ensure_ascii=False, indent=2), None)
    else:
        _write_text(_format_validate_report(result, source_name, args.data), None)
    return 0 if result["ok"] else 1


def main(argv: list[str] | None = None) -> int:
    _init_stdout()
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        _build_parser().print_help()
        return 0
    if argv[0] in ("-V", "--version"):
        print(f"datadesc {VERSION}")
        return 0
    known = {"profile", "describe", "desc", "mock", "validate"}
    if argv[0] not in known and (argv[0] == "-" or not argv[0].startswith("-")):
        argv.insert(0, "profile")
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.cmd in ("profile", "describe", "desc"):
            return cmd_profile(args)
        if args.cmd == "mock":
            return cmd_mock(args)
        if args.cmd == "validate":
            return cmd_validate(args)
        parser.print_help()
        return 2
    except DatadescError as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 2
    except BrokenPipeError:  # 例如 `| head`
        try:
            sys.stdout.close()
        except Exception:
            pass
        return 0


if __name__ == "__main__":
    raise SystemExit(main())



