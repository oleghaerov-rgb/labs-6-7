"""Проверка прав одинакова для интерфейса и для записи изменений."""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def connect(path=ROOT / "city.sqlite3"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    if not db.execute("SELECT 1 FROM sqlite_master WHERE name='policies'").fetchone():
        db.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    return db


def context(db, employee_id):
    employee = db.execute("""
        SELECT e.*, d.work_id, d.name AS department, r.name AS role, z.name AS district
        FROM employees e JOIN roles r ON r.id=e.role_id
        LEFT JOIN departments d ON d.id=e.department_id
        LEFT JOIN districts z ON z.id=e.district_id WHERE e.id=?
    """, (employee_id,)).fetchone()
    if employee is None:
        raise PermissionError("Неизвестный сотрудник")
    rules = db.execute("""
        SELECT a.*, p.criteria FROM policies p JOIN actions a ON a.id=p.action_id
        WHERE p.enabled=1 AND p.role_id=? ORDER BY a.id
    """, (employee["role_id"],)).fetchall()
    return dict(employee), rules


def matches(employee, request, criteria):
    for field, expected in json.loads(criteria).items():
        if isinstance(expected, str) and expected.startswith("$"):
            expected = employee.get(expected[1:])
        if expected is None or request.get(field) != expected:
            return False
    return True


def permissions(employee, rules, request):
    readable = False
    actions = {}
    for rule in rules:
        if matches(employee, request, rule["criteria"]):
            if rule["operation"] == "read":
                readable = True
            else:
                actions[rule["id"]] = rule
    # None означает полный запрет, пустой словарь — только чтение.
    return actions if readable else None


REQUESTS = """
    SELECT q.*, w.name AS work, z.name AS district FROM requests q
    JOIN work_types w ON w.id=q.work_id JOIN districts z ON z.id=q.district_id
"""


def visible(db, employee_id):
    with db:
        db.execute("BEGIN")
        employee, rules = context(db, employee_id)
        result = {}
        for row in db.execute(REQUESTS + " ORDER BY q.id"):
            request = dict(row)
            actions = permissions(employee, rules, request)
            if actions is not None:
                result[row["id"]] = (request, actions)
        return employee, result


def perform(db, employee_id, request_id, action_id):
    with db:
        db.execute("BEGIN IMMEDIATE")
        employee, rules = context(db, employee_id)
        row = db.execute(REQUESTS + " WHERE q.id=?", (request_id,)).fetchone()
        actions = permissions(employee, rules, dict(row)) if row else None
        if not actions or action_id not in actions:
            raise PermissionError("Действие недоступно. Проверь права и статус заявки.")
        target = actions[action_id]["target"]
        db.execute("UPDATE requests SET status=? WHERE id=?", (target, request_id))
        return target
