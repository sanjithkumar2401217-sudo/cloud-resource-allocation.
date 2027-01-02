
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_PATH = os.path.join(BASE_DIR, "cloud_allocation.db")


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def initialize_database():
    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS virtual_machines (
                vm_id TEXT PRIMARY KEY,
                cpu INTEGER NOT NULL,
                ram INTEGER NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS workloads (
                workload_id TEXT PRIMARY KEY,
                cpu INTEGER NOT NULL,
                ram INTEGER NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS simulation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                algorithm TEXT NOT NULL,
                allocated INTEGER,
                unallocated INTEGER,
                performance_score REAL,
                execution_time REAL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_vms(vms):
    with get_connection() as conn:
        conn.execute("DELETE FROM virtual_machines")

        for vm in vms:
            conn.execute("""
                INSERT INTO virtual_machines (vm_id, cpu, ram)
                VALUES (?, ?, ?)
            """, (vm["vm_id"], int(vm["cpu"]), int(vm["ram"])))


def load_vms():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT vm_id, cpu, ram FROM virtual_machines"
        ).fetchall()

    return [
        {"vm_id": row[0], "cpu": row[1], "ram": row[2]}
        for row in rows
    ]


def save_workloads(workloads):
    with get_connection() as conn:
        conn.execute("DELETE FROM workloads")

        for workload in workloads:
            conn.execute("""
                INSERT INTO workloads (workload_id, cpu, ram)
                VALUES (?, ?, ?)
            """, (
                workload["workload_id"],
                int(workload["cpu"]),
                int(workload["ram"])
            ))


def load_workloads():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT workload_id, cpu, ram FROM workloads"
        ).fetchall()

    return [
        {"workload_id": row[0], "cpu": row[1], "ram": row[2]}
        for row in rows
    ]


def save_simulation(
    algorithm,
    allocated,
    unallocated,
    performance_score,
    execution_time
):
    initialize_database()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO simulation_history (
                algorithm,
                allocated,
                unallocated,
                performance_score,
                execution_time
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            algorithm,
            int(allocated),
            int(unallocated),
            float(performance_score),
            float(execution_time)
        ))


def load_simulation_history():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT
                id,
                algorithm,
                allocated,
                unallocated,
                performance_score,
                execution_time,
                created_at
            FROM simulation_history
            ORDER BY id DESC
        """).fetchall()

    columns = [
        "id",
        "algorithm",
        "allocated",
        "unallocated",
        "performance_score",
        "execution_time",
        "created_at"
    ]

    return [dict(zip(columns, row)) for row in rows]


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully!")
