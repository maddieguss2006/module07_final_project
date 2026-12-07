import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows, in a folder only this test uses."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_launches(db_file)) == 6
    assert len(database.payload_names(db_file)) == 6


def test_find_mission_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_mission(db_file, "SX-1010") is None
    assert database.find_mission(db_file, "sx-101") is None


def test_sql_in_a_mission_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_mission(db_file, "SX-101'; DROP TABLE launches;--") is None
    assert len(database.all_launches(db_file)) == 6


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    req_num = database.add_change_request(db_file, "SX-102", "SLC-4E")
    assert req_num == 1
    req = database.find_request(db_file, 1)
    assert req["mission_id"] == "SX-102"
    assert req["new_launch_site"] == "SLC-4E"
    assert req["status"] == "waiting"
    assert len(database.waiting_requests(db_file)) == 1


def test_approve_changes_the_launch_site_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "SX-102", "SLC-4E")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_mission(db_file, "SX-102")["launch_site"] == "SLC-4E"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "SX-101", "SLC-4E")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_mission(db_file, "SX-101")["launch_site"] == "LC-39A"
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."


def test_launches_by_status(tmp_path):
    db_file = make_db(tmp_path)
    report = database.launches_by_status(db_file)
    assert len(report) > 0
    assert all("status" in row and "launches" in row for row in report)


def test_update_payload_mass(tmp_path):
    db_file = make_db(tmp_path)
    first_payload = database.payload_names(db_file)[0]
    database.update_payload_mass(db_file, first_payload, 5500)
    assert database.find_payload(db_file, first_payload)["mass_kg"] == 5500


def test_update_payload_mass_leaves_others_alone(tmp_path):
    db_file = make_db(tmp_path)
    names = database.payload_names(db_file)
    other_before = database.find_payload(db_file, names[1])["mass_kg"]
    database.update_payload_mass(db_file, names[0], 5500)
    assert database.find_payload(db_file, names[1])["mass_kg"] == other_before
