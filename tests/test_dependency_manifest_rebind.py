import json

from ci import update_weight_manifest as manifest


def test_explicit_rebind_changes_only_updated_dependency_artifact(tmp_path, monkeypatch):
    project = tmp_path / "pyproject.toml"
    project.write_text('[project]\ndependencies = ["fixture-a==1.0", "fixture-b==2.0"]\n', encoding="utf-8")
    (tmp_path / "README.md").write_text("unchanged\n", encoding="utf-8")
    target = tmp_path / "weights" / "manifest.json"
    monkeypatch.setattr(manifest, "ROOT", tmp_path)
    monkeypatch.setattr(manifest, "MANIFEST_PATH", target)
    assert manifest.main(["--write"]) == 0
    original = target.read_bytes()
    project.write_text('[project]\ndependencies = ["fixture-a==1.1", "fixture-b==2.0.1"]\n', encoding="utf-8")
    assert manifest.main(["--check"]) == 1
    assert target.read_bytes() == original
    assert manifest.main(["--write"]) == 0
    assert manifest.main(["--check"]) == 0
    before = {item["path"]: item for item in json.loads(original)["artifacts"]}
    after = {item["path"]: item for item in json.loads(target.read_bytes())["artifacts"]}
    assert before.keys() == after.keys()
    assert {path for path in before if before[path] != after[path]} == {"pyproject.toml"}
    assert before["pyproject.toml"]["bytes"] != after["pyproject.toml"]["bytes"]
    assert before["pyproject.toml"]["sha256"] != after["pyproject.toml"]["sha256"]
    project.write_text("[project]\n", encoding="utf-8")
    assert manifest.main(["--check"]) == 1
