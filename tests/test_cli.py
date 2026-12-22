from weatherflow import cli


def test_run_stops_at_the_first_failing_step(monkeypatch) -> None:
    calls = []

    def fake_fetch(settings):
        calls.append("fetch")
        return 0

    def fake_transform(settings):
        calls.append("transform")
        return 1  # pretend this step failed

    def fake_load(settings):
        calls.append("load")
        return 0

    def fake_report(settings):
        calls.append("report")
        return 0

    monkeypatch.setattr(cli, "run_fetch", fake_fetch)
    monkeypatch.setattr(cli, "run_transform", fake_transform)
    monkeypatch.setattr(cli, "run_load", fake_load)
    monkeypatch.setattr(cli, "run_report", fake_report)

    exit_code = cli.run_all(settings=None)

    assert exit_code == 1
    assert calls == ["fetch", "transform"]
