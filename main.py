import csv
import io
import os
import zipfile
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "enron_spam_data.zip")
PHISHING_WORDS = [
    "verify your account", "confirm your", "update your account", "password", "login", "log in",
    "click here", "click below", "urgent", "immediately", "suspended", "locked", "bank account",
    "credit card", "social security", "wire transfer", "winner", "you have won", "claim your",
    "act now", "limited time", "http://", "https://", "www."]


def load_data(path):
    texts, labels, seen = [], [], set()
    csv.field_size_limit(10000000)
    with zipfile.ZipFile(path) as archive:
        with archive.open("enron_spam_data.csv") as raw:
            for row in csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8")):
                text = " ".join((row["Subject"] + " " + row["Message"]).lower().split())
                if text not in seen:
                    seen.add(text)
                    texts.append(text)
                    labels.append(row["Spam/Ham"])
    return texts, labels


def train_model(texts, labels):
    x_train, x_test, y_train, y_test = train_test_split(texts, labels, test_size=0.2, random_state=42, stratify=labels)
    vectorizer = CountVectorizer(stop_words="english")
    model = MultinomialNB().fit(vectorizer.fit_transform(x_train), y_train)
    pred = model.predict(vectorizer.transform(x_test))
    scores = {
        "Accuracy": accuracy_score(y_test, pred),
        "Precision": precision_score(y_test, pred, pos_label="spam"),
        "Recall": recall_score(y_test, pred, pos_label="spam"),
        "F1-score": f1_score(y_test, pred, pos_label="spam"),
    }
    return vectorizer, model, scores


def find_phishing_signs(text):
    found = []
    for word in PHISHING_WORDS:
        if word in text.lower():
            found.append(word)
    return found


def read_email():
    print("\nPaste the email text. Type END on a new line when finished.")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            return None
        if line.strip() == "END":
            return "\n".join(lines).strip()
        lines.append(line)


def ask_again():
    answer = ""
    while answer != "y" and answer != "n":
        try:
            answer = input("Analyze another email? (y/n): ").strip().lower()
        except EOFError:
            return False
    return answer == "y"


def main():
    if not os.path.exists(DATA_PATH):
        print("Dataset not found. See README.md to download it into the data folder.")
        return
    print("Loading dataset and training model...")
    texts, labels = load_data(DATA_PATH)
    vectorizer, model, scores = train_model(texts, labels)
    print("Test set results:")
    for name in scores:
        print(f"  {name}: {scores[name]:.4f}")
    while True:
        text = read_email()
        if text is None:
            break
        if text == "":
            print("Email text cannot be empty. Please try again.")
            continue
        print("Prediction:", model.predict(vectorizer.transform([text]))[0].upper())
        signs = find_phishing_signs(text)
        if len(signs) == 0:
            signs = ["none"]
        print("Possible phishing signs:", ", ".join(signs))
        if not ask_again():
            break
    print("Goodbye.")


if __name__ == "__main__":
    main()
