from __future__ import annotations

from tools import update


def test_update_runs_the_pipeline_in_order(monkeypatch) -> None:
    calls: list[str] = []

    for name in ("discover", "convert", "generate", "validate"):
        module = getattr(update, name)
        monkeypatch.setattr(
            module,
            "main",
            lambda argv, name=name: calls.append(name) or 0,
        )

    assert update.main(["--skip-discover", "--quiet"]) == 0
    assert calls == ["convert", "generate", "validate"]


def test_update_includes_discovery_by_default(monkeypatch) -> None:
    calls: list[str] = []

    for name in ("discover", "convert", "generate", "validate"):
        module = getattr(update, name)
        monkeypatch.setattr(
            module,
            "main",
            lambda argv, name=name: calls.append(name) or 0,
        )

    assert update.main(["--quiet"]) == 0
    assert calls == ["discover", "convert", "generate", "validate"]


def test_update_stops_at_the_first_failure(monkeypatch) -> None:
    calls: list[str] = []

    def convert_fails(argv):
        calls.append("convert")
        return 1

    monkeypatch.setattr(update.convert, "main", convert_fails)
    monkeypatch.setattr(
        update.generate,
        "main",
        lambda argv: calls.append("generate") or 0,
    )
    monkeypatch.setattr(
        update.validate,
        "main",
        lambda argv: calls.append("validate") or 0,
    )

    assert update.main(["--skip-discover", "--quiet"]) == 1
    assert calls == ["convert"]
