# database.py
# Author: Madison Riley Guss

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_mission(db_file, mission_id):
    """Return one launch row, or None if there is no mission with this exact ID."""
    return query_one(
        db_file, "SELECT * FROM launches WHERE mission_id = ?", (mission_id,)
    )


def all_launches(db_file):
    """Return every launch row ordered by mission_id."""
    return query_all(db_file, "SELECT * FROM launches ORDER BY mission_id")


def payload_names(db_file):
    """Return the name of every payload ordered by name."""
    rows = query_all(db_file, "SELECT name FROM payloads ORDER BY name")
    return [row["name"] for row in rows]


def find_payload(db_file, name):
    """Return one payload row, or None if there is no payload with this name."""
    return query_one(db_file, "SELECT * FROM payloads WHERE name = ?", (name,))


def add_change_request(db_file, mission_id, new_launch_site):
    """File a new launch-site change request and return its request number."""
    sql = "INSERT INTO change_requests (mission_id, new_launch_site) VALUES (?, ?)"
    return change(db_file, sql, (mission_id, new_launch_site))


def find_request(db_file, number):
    """Return one change request, or None if there is no request with this number."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Return change requests still waiting for staff, oldest first."""
    sql = "SELECT * FROM change_requests WHERE status = 'waiting' ORDER BY number"
    return query_all(db_file, sql)


def approve_request(db_file, number):
    """Approve one waiting request: update the launch site and mark approved."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    conn = sqlite3.connect(db_file)
    conn.execute(
        "UPDATE launches SET launch_site = ? WHERE mission_id = ?",
        (request["new_launch_site"], request["mission_id"]),
    )
    conn.execute(
        "UPDATE change_requests SET status = 'approved' WHERE number = ?", (number,)
    )
    conn.commit()
    conn.close()
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Reject one waiting request. The launch record does not change."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    sql = "UPDATE change_requests SET status = 'rejected' WHERE number = ?"
    change(db_file, sql, (number,))
    return f"Request {number} rejected."


def launches_by_status(db_file):
    """Return how many launches have each status."""
    sql = "SELECT status, COUNT(*) AS launches FROM launches GROUP BY status ORDER BY status"
    return query_all(db_file, sql)


def update_payload_mass(db_file, name, mass_kg):
    """Set the mass_kg of one payload."""
    change(db_file, "UPDATE payloads SET mass_kg = ? WHERE name = ?", (mass_kg, name))


def reset_database(db_file):
    """Drop SpaceX tables, then recreate and seed them from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS payloads")
    conn.execute("DROP TABLE IF EXISTS launches")
    conn.commit()
    conn.close()
    create_tables(db_file)
