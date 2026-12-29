"""Files attached to a question: what is accepted, where it lands, and what the bot is told."""
import pytest
from fastapi.testclient import TestClient

from lemma.api.app import app
from lemma.core import attachments, claude_cli

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 20


@pytest.fixture(autouse=True)
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(attachments, "DIR", tmp_path)
    return tmp_path


def test_the_bytes_decide_the_kind_and_the_name_is_safe(folder):
    assert attachments.save("chart.JPEG", PNG).endswith("/chart.png")
    bad = attachments.save("../../a]b/c.csv", b"x,y\n1,2\n")
    assert (folder / bad).resolve().is_relative_to(folder.resolve())
    assert attachments.MARK.fullmatch(f"[Attached: {bad}]")
    assert attachments.save("fake.png", b"only words").endswith("/fake.txt")
    assert (folder / attachments.save("x.csv", "a,é".encode("utf-16"))).read_text(encoding="utf-8") == "a,é"
    long = attachments.save("n" * 300 + ".csv", b"1")
    assert attachments.paths(f"[Attached: {long}]")


@pytest.mark.parametrize("data", [b"", b"PK\x03\x04\x00\x00\xff\xfe", b"\x00\x00\x00\x18ftypheic"])
def test_a_kind_the_bots_cannot_read_is_refused(data):
    with pytest.raises(ValueError):
        attachments.save("x.xlsx", data)


def test_only_stored_files_are_found():
    assert attachments.find("../../../etc/passwd") is None
    assert attachments.find("aaaaaaaaaaaa/..") is None
    assert attachments.paths("[Attached: aaaaaaaaaaaa/gone.png]") == []


def test_the_bot_reads_new_files_and_only_knows_of_old_ones():
    old, new = attachments.save("old.png", PNG), attachments.save("new.png", PNG)
    said = attachments.note(f"Earlier in this chat:\nQ: a [Attached: {old}]\nA: b\n\nNew question: c\n\n[Attached: {new}]")
    first, _, second = said.partition("Files from earlier")
    assert new in first and old not in first and old in second
    assert attachments.note("no files") == ""


def test_a_file_name_is_not_the_symbol():
    assert claude_cli.find_symbol(f"what is this [Attached: {attachments.save('gold.png', PNG)}]") is None


def test_routes():
    c = TestClient(app, base_url="http://localhost")
    r = c.post("/api/attachments?name=my chart.png", content=PNG)
    assert r.status_code == 200
    file = r.json()["file"]
    got = c.get(f"/api/attachments/{file}")
    assert got.content == PNG and got.headers["content-type"] == "image/png"
    page = c.post("/api/attachments?name=a.html", content=b"<script>1</script>").json()["file"]
    assert c.get(f"/api/attachments/{page}").status_code == 404
    assert c.post("/api/attachments?name=a.zip", content=b"PK\x03\x04\x00").status_code == 422
