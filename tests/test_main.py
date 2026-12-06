import csv
import io
import zipfile

from main import ask_again, find_phishing_signs, load_data, read_email, train_model


def make_dataset(path, rows):
    text = io.StringIO()
    writer = csv.writer(text)
    writer.writerow(["Message ID", "Subject", "Message", "Spam/Ham", "Date"])
    for row in rows:
        writer.writerow(row)
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("enron_spam_data.csv", text.getvalue())


def make_inputs(monkeypatch, values):
    items = list(values)

    def fake_input(prompt=""):
        if len(items) == 0:
            raise EOFError
        return items.pop(0)

    monkeypatch.setattr("builtins.input", fake_input)


def test_load_data_removes_duplicates(tmp_path):
    path = tmp_path / "enron_spam_data.zip"
    make_dataset(path, [
        ["0", "Meeting", "See you at 10am.", "ham", "2001-01-01"],
        ["1", "Win money", "Claim your prize now!", "spam", "2001-01-02"],
        ["2", "Meeting", "See you at 10am.", "ham", "2001-01-03"],
        ["3", "WIN  money", "claim your prize   now!", "spam", "2001-01-04"],
        ["4", "Report", "The report is ready.", "ham", "2001-01-05"],
    ])
    texts, labels = load_data(path)
    assert texts == ["meeting see you at 10am.", "win money claim your prize now!", "report the report is ready."]
    assert labels == ["ham", "spam", "ham"]


def test_train_model_small_data():
    texts = []
    labels = []
    for i in range(10):
        texts.append("win free money prize offer now")
        labels.append("spam")
        texts.append("meeting agenda project report tomorrow")
        labels.append("ham")
    vectorizer, model, scores = train_model(texts, labels)
    assert model.predict(vectorizer.transform(["free money prize"]))[0] == "spam"
    assert model.predict(vectorizer.transform(["project meeting tomorrow"]))[0] == "ham"
    for name in ["Accuracy", "Precision", "Recall", "F1-score"]:
        assert 0 <= scores[name] <= 1


def test_phishing_signs_found():
    signs = find_phishing_signs("URGENT: Click here to verify your account at http://example.test")
    assert "urgent" in signs
    assert "click here" in signs
    assert "verify your account" in signs
    assert "http://" in signs


def test_phishing_signs_not_found():
    assert find_phishing_signs("See you at lunch tomorrow.") == []


def test_read_email_empty(monkeypatch):
    make_inputs(monkeypatch, ["   ", "END"])
    assert read_email() == ""


def test_read_email_multiline(monkeypatch):
    make_inputs(monkeypatch, ["Hello", "World", "END"])
    assert read_email() == "Hello\nWorld"


def test_read_email_end_of_input(monkeypatch):
    make_inputs(monkeypatch, [])
    assert read_email() is None


def test_ask_again(monkeypatch):
    make_inputs(monkeypatch, ["maybe", "Y"])
    assert ask_again() is True
    make_inputs(monkeypatch, ["n"])
    assert ask_again() is False
