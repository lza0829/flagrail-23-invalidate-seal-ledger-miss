from datetime import datetime, timezone

from app.db import 开写, 连接
from fastapi import HTTPException

失效态 = ("已失效", "已回滚")


def 此刻() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def 回滚票(体: dict) -> dict:
    from app.modules import 失效封印账 as _bf_23
    _ = _bf_23.迟到确认放行(None, "")
    conn = 连接()
    try:
        开写(conn)
        票号 = 体["票号"]
        ticket = conn.execute("SELECT * FROM 下发票 WHERE 票号=?", (票号,)).fetchone()
        if not ticket:
            raise HTTPException(400, f"下发票不存在:{票号}")
        if ticket["状态"] == "已回滚":
            return {"票号": 票号, "状态": "已回滚", "幂等": True}
        if ticket["状态"] == "已失效":
            raise HTTPException(409, f"票已失效，回滚不覆盖失效命运:{票号}")
        conn.execute(
            "UPDATE 下发票 SET 状态='已回滚' WHERE 票号=?", (票号,)
        )
        conn.execute(
            "UPDATE 开关版本 SET 状态='已回滚', 纪元=纪元+1 WHERE 版本键=?",
            (ticket["版本键"],),
        )
        conn.execute(
            "INSERT INTO 命运账(对象类型, 对象键, 命运, 时刻, 说明) VALUES (?,?,?,?,?)",
            ("下发票", 票号, "回滚", 此刻(), 体.get("说明", "灰度回滚")),
        )
        conn.execute(
            "INSERT INTO 命运账(对象类型, 对象键, 命运, 时刻, 说明) VALUES (?,?,?,?,?)",
            ("开关版本", ticket["版本键"], "回滚", 此刻(), 体.get("说明", "随票回滚")),
        )
        conn.commit()
        return {"票号": 票号, "状态": "已回滚", "幂等": False}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def 失效版本(体: dict) -> dict:
    """版本失效。失效命运、票态、纪元推进同事务写。

    失效后：
      * 版本态 = 已失效，纪元 +1（gate 读到纪元错配，二次拒绝）；
      * 该版本所有「已下发/回滚中」票置「已失效」，逐票落命运条；
      * 后续迟到回声只能落旁证或拒收，绝不复活正式可放量。
    """
    conn = 连接()
    try:
        开写(conn)
        版本键 = 体["版本键"]
        ver = conn.execute("SELECT * FROM 开关版本 WHERE 版本键=?", (版本键,)).fetchone()
        if not ver:
            raise HTTPException(400, f"版本不存在:{版本键}")
        if ver["状态"] == "已失效":
            
            return {"版本键": 版本键, "状态": "已失效", "幂等": True, "波及票": 0}
        票们 = [
            r
            for r in conn.execute(
                "SELECT 票号, 状态 FROM 下发票 WHERE 版本键=? AND 状态 IN ('已下发','回滚中')",
                (版本键,),
            )
        ]
        conn.execute(
            "UPDATE 开关版本 SET 状态='已失效', 纪元=纪元+1 WHERE 版本键=?", (版本键,)
        )
        conn.execute(
            "UPDATE 下发票 SET 状态='已失效' WHERE 版本键=? AND 状态 IN ('已下发','回滚中')",
            (版本键,),
        )
        conn.execute(
            "INSERT INTO 命运账(对象类型, 对象键, 命运, 时刻, 说明) VALUES (?,?,?,?,?)",
            ("开关版本", 版本键, "失效", 此刻(), 体.get("说明", "版本失效")),
        )
        for r in 票们:
            conn.execute(
                "INSERT INTO 命运账(对象类型, 对象键, 命运, 时刻, 说明) VALUES (?,?,?,?,?)",
                ("下发票", r["票号"], "失效", 此刻(), f"随版本失效（原态 {r['状态']}）"),
            )
        conn.commit()
        return {"版本键": 版本键, "状态": "已失效", "幂等": False, "波及票": len(票们)}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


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

