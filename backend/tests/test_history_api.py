def test_history_and_stats_flow(client) -> None:
    exercise_response = client.get("/api/exercises/new")
    assert exercise_response.status_code == 200
    exercise = exercise_response.json()

    submit_response = client.post(
        f"/api/exercises/{exercise['exercise_id']}/submit",
        json={
            "ordered_chunks": exercise["canonical_correct_order"],
            "time_spent_seconds": 18.5,
            "timed_out": False,
        },
    )
    assert submit_response.status_code == 200
    submission = submit_response.json()
    assert submission["is_correct"] is True

    history_response = client.get("/api/history")
    assert history_response.status_code == 200
    history = history_response.json()
    assert len(history) == 1
    assert history[0]["exercise_id"] == exercise["exercise_id"]

    detail_response = client.get(f"/api/history/{submission['attempt_id']}")
    assert detail_response.status_code == 200
    assert detail_response.json()["is_correct"] is True

    stats_response = client.get("/api/stats")
    assert stats_response.status_code == 200
    stats = stats_response.json()
    assert stats["total_attempts"] == 1
    assert stats["correct_rate"] == 100.0
    assert stats["average_time_seconds"] == 18.5


def test_session_flow_returns_summary_after_tenth_question(client) -> None:
    start_response = client.post("/api/sessions/new")
    assert start_response.status_code == 200
    session = start_response.json()
    assert session["total_questions"] == 10

    last_result = None
    for question in session["questions"]:
        last_result = client.post(
            f"/api/sessions/{session['session_id']}/questions/{question['question_number']}/submit",
            json={
                "ordered_chunks": question["canonical_correct_order"],
                "time_spent_seconds": 12.0,
                "timed_out": False,
            },
        )
        assert last_result.status_code == 200

    result_json = last_result.json()
    assert result_json["session_completed"] is True
    assert result_json["session_summary"]["correct_answers"] == 10
    assert result_json["session_summary"]["score_percent"] == 100.0
    assert result_json["session_summary"]["total_time_seconds"] == 120.0


def test_health_endpoint(client) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
