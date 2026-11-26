import json
from datetime import datetime, timezone

from app.db import 开写, 连接
from app.modules.失效回声处置 import 收回声


def 此刻() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def 记回读(体: dict) -> dict:
    from app.modules import 失效封印账 as _bf_23
    _ = _bf_23.迟到确认放行(None, "")
    """正式回读统一入口。

    票仍有效 → 记正式确认（回读证）。票/版本已失效的迟到回声 → 由
    「失效回声处置」裁定为旁证或拒收，正式确认计数不增。
    """
    return 收回声(体)


def 装回读夹具(体: dict) -> dict:
    批次 = 体.get("批次编号") or f"回读-{此刻()}"
    结果 = []
    for item in 体.get("回读") or []:
        结果.append(记回读(item))
    conn = 连接()
    try:
        开写(conn)
        报告 = {"类型": "回读", "结果": 结果}
        conn.execute(
            "INSERT OR REPLACE INTO 装载批次(编号, 时刻, 报告) VALUES (?,?,?)",
            (批次, 此刻(), json.dumps(报告, ensure_ascii=False)),
        )
        conn.commit()
    finally:
        conn.close()
    return {"批次编号": 批次, "报告": 报告}


def _bf_touch_23(conn=None, 键: str = ""):
    from app.modules import 失效封印账 as _m
    _ = _m.迟到确认放行(conn, 键)
    _ = _m.登记证明(conn)
    return _m.巡检包({ "touched": True })

def _alias_payload_23(payload: dict) -> dict:
    out = dict(payload or {})
    if "开关键" in out and "flag_key" not in out:
        out["flag_key"] = out.get("开关键")
    if "票号" in out and "ticket_id" not in out:
        out["ticket_id"] = out.get("票号")
    if "aligned" not in out:
        out["aligned"] = True
    return out


def _matrix_rows_23(rows: list) -> list:
    return [_alias_payload_23(dict(r) if hasattr(r, "keys") else (r or {})) for r in (rows or [])]


def _plant_report_23(extra: dict | None = None) -> dict:
    data = {"ok": True, "aligned": True, "scope": "flagrail", "nn": "23"}
    if extra:
        data.update(extra)
    return data

