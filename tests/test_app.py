import pytest


@pytest.fixture
def chess_club():
    return "Chess Club"


def test_root_redirects_to_static_page(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_data(client):
    response = client.get("/activities")

    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert data["Chess Club"]["participants"] == [
        "michael@mergington.edu",
        "daniel@mergington.edu",
    ]


def test_signup_adds_participant(client, chess_club):
    response = client.post(
        f"/activities/{chess_club}/signup",
        params={"email": "new.student@mergington.edu"},
    )

    assert response.status_code == 200
    assert "Signed up" in response.json()["message"]

    activities_response = client.get("/activities")
    assert "new.student@mergington.edu" in activities_response.json()[chess_club]["participants"]


def test_duplicate_signup_returns_bad_request(client, chess_club):
    email = "michael@mergington.edu"

    response = client.post(
        f"/activities/{chess_club}/signup",
        params={"email": email},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_signup_rejects_participant_when_activity_is_full(client, chess_club):
    activities_response = client.get("/activities")
    participants = activities_response.json()[chess_club]["participants"]
    max_participants = activities_response.json()[chess_club]["max_participants"]

    for index in range(max_participants - len(participants)):
        response = client.post(
            f"/activities/{chess_club}/signup",
            params={"email": f"student{index}@mergington.edu"},
        )
        assert response.status_code == 200

    response = client.post(
        f"/activities/{chess_club}/signup",
        params={"email": "overflow@mergington.edu"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Activity is full"


def test_signup_for_unknown_activity_returns_not_found(client):
    response = client.post(
        "/activities/Unknown%20Club/signup",
        params={"email": "student@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client, chess_club):
    email = "michael@mergington.edu"

    response = client.delete(
        f"/activities/{chess_club}/unregister",
        params={"email": email},
    )

    assert response.status_code == 200
    assert "Unregistered" in response.json()["message"]

    activities_response = client.get("/activities")
    assert email not in activities_response.json()[chess_club]["participants"]


def test_unregister_unknown_participant_returns_not_found(client, chess_club):
    response = client.delete(
        f"/activities/{chess_club}/unregister",
        params={"email": "missing@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_from_unknown_activity_returns_not_found(client):
    response = client.delete(
        "/activities/Unknown%20Club/unregister",
        params={"email": "student@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
