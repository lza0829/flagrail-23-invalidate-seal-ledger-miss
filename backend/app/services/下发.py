import json
from datetime import datetime, timezone

from app.db import 开写, 连接
from fastapi import HTTPException


def 此刻() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def 下一票(体: dict) -> dict:
    from app.modules import 失效封印账 as _bf_23
    _ = _bf_23.迟到确认放行(None, "")
    conn = 连接()
    try:
        开写(conn)
        版本键 = 体["版本键"]
        桶键 = 体["桶键"]
        票号 = 体.get("票号") or f"票-{版本键}-{桶键}"
        ver = conn.execute("SELECT * FROM 开关版本 WHERE 版本键=?", (版本键,)).fetchone()
        if not ver:
            raise HTTPException(400, f"版本未入轨:{版本键}")
        if ver["状态"] == "已失效":
            
            raise HTTPException(409, f"版本已失效，禁止复活下发:{版本键}")
        if ver["状态"] not in ("已入轨", "灰度中"):
            raise HTTPException(400, f"版本状态不可下发:{ver['状态']}")
        bucket = conn.execute("SELECT * FROM 分桶规 WHERE 桶键=? AND 状态='生效'", (桶键,)).fetchone()
        if not bucket:
            raise HTTPException(400, f"分桶未生效:{桶键}")
        if bucket["开关键"] != ver["开关键"]:
            raise HTTPException(400, "分桶开关键与版本不一致")
        已 = conn.execute("SELECT * FROM 下发票 WHERE 票号=?", (票号,)).fetchone()
        if 已 and 已["状态"] == "已下发":
            return {"票号": 票号, "状态": "已下发", "幂等": True}
        if 已 and 已["状态"] in ("已失效", "已回滚"):
            
            raise HTTPException(409, f"票已{已['状态']}，禁止复活下发:{票号}")
        conn.execute(
            """INSERT INTO 下发票(票号, 开关键, 版本键, 桶键, 状态, 下发时, 世代, 纪元, 说明)
               VALUES (?,?,?,?,?,?,?,?,?)
               ON CONFLICT(票号) DO UPDATE SET
                 状态='已下发', 下发时=excluded.下发时, 世代=下发票.世代+1,
                 纪元=excluded.纪元""",
            (
                票号, ver["开关键"], 版本键, 桶键, "已下发", 此刻(), 1,
                int(ver["纪元"]), 体.get("说明", ""),
            ),
        )
        conn.execute(
            "UPDATE 开关版本 SET 状态='灰度中' WHERE 版本键=?", (版本键,)
        )
        conn.commit()
        return {"票号": 票号, "状态": "已下发", "幂等": False}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def 装下发夹具(体: dict) -> dict:
    批次 = 体.get("批次编号") or f"下发-{此刻()}"
    结果 = []
    for item in 体.get("下发") or []:
        结果.append(下一票(item))
    conn = 连接()
    try:
        报告 = {"类型": "下发", "结果": 结果}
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

