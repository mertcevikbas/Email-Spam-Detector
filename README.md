# Email Spam Detector

A command-line tool that classifies an email as **spam** or **ham** (not spam) using a Multinomial Naive Bayes model trained on the Enron-Spam dataset. It also highlights possible phishing signs with simple keyword checks.

> **Disclaimer:** The spam prediction and the phishing hints are not security decisions. They are statistical and keyword-based guesses that can be wrong in both directions. Do not rely on this tool to decide whether an email, link or attachment is safe.

## Features

- Duplicate emails removed before the train/test split
- Text vectorization with `CountVectorizer` (English stop words removed)
- Multinomial Naive Bayes classifier
- 80/20 stratified train/test split (`random_state=42`)
- Accuracy, precision, recall and F1-score reported on the test set
- Keyword-based phishing hints (e.g. "verify your account", "click here", links)
- Multi-line email input, empty-input check, and repeated analysis

## Dataset

**Enron-Spam** by V. Metsis, I. Androutsopoulos and G. Paliouras, described in
*"Spam Filtering with Naive Bayes – Which Naive Bayes?"* (CEAS 2006).

- Original data and documentation: http://www2.aueb.gr/users/ion/data/enron-spam/
- CSV version used here: [MWiechmann/enron_spam_data](https://github.com/MWiechmann/enron_spam_data), licensed under **GPL-3.0**
- Size: 33,716 emails (17,171 spam, 16,545 ham)

The dataset is **not included** in this repository. Download it manually:

1. Download [enron_spam_data.zip](https://github.com/MWiechmann/enron_spam_data/raw/master/enron_spam_data.zip).
2. Place the file, without unzipping it, in the `data/` folder:

```text
Email-Spam-Detector/
└── data/
    └── enron_spam_data.zip
```

### Preprocessing

The subject and body of each email are joined, converted to lowercase, and whitespace is normalized. Emails with identical text are then removed, keeping the first copy, so the same email can never appear in both the training and test sets. This removes 3,578 duplicates and leaves **30,138 unique emails** (14,548 spam, 15,590 ham). No duplicate group had conflicting labels.

## Installation

Requires Python 3.10+.

```bash
git clone <your-repo-url>
cd Email-Spam-Detector
python -m venv .venv
```

Activate the environment:

```bash
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Paste the email text, then type `END` on a new line. Example session:

```text
Loading dataset and training model...
Test set results:
  Accuracy: 0.9874
  Precision: 0.9876
  Recall: 0.9863
  F1-score: 0.9869

Paste the email text. Type END on a new line when finished.
Subject: Your account has been suspended
Dear customer, click here to verify your account immediately: http://example-secure-login.test
END
Prediction: SPAM
Possible phishing signs: verify your account, login, click here, immediately, suspended, http://
Analyze another email? (y/n): n
Goodbye.
```

## Results

Measured on the 6,028-email test set (training set: 24,110 emails) after duplicate removal, with spam as the positive class:

| Metric    | Score  |
|-----------|--------|
| Accuracy  | 0.9874 |
| Precision | 0.9876 |
| Recall    | 0.9863 |
| F1-score  | 0.9869 |

Confusion matrix:

|                 | Predicted ham | Predicted spam |
|-----------------|---------------|----------------|
| **Actual ham**  | 3082          | 36             |
| **Actual spam** | 40            | 2870           |

Results were produced with scikit-learn 1.9.1 on Python 3.12.

## Tests

```bash
python -m pytest
```

The tests use small synthetic examples only, so they do not need the real dataset. GitHub Actions runs them automatically on every push and pull request (see `.github/workflows/tests.yml`).

## Limitations

- Predictions and phishing hints are not security decisions (see the disclaimer above).
- The dataset is from the early 2000s. Modern spam and phishing styles may not be recognized well.
- Ham emails come from Enron employees, so the model is biased toward corporate business language from that time.
- Bag-of-words ignores word order and context, and it can be fooled by misspellings or text hidden in images or HTML.
- Duplicate removal only catches identical texts. Near-duplicates, such as the same spam template with small changes, can still appear in both sets, so real-world performance is likely lower than the scores above.
- The model is retrained on every start, which takes a few seconds.
- Phishing hints are plain keyword matches. They can give false alarms (e.g. a normal email containing "password") and do not check links, senders or attachments.
- This is a learning project and is not intended to replace a production spam filter.

## Project Structure

```text
Email-Spam-Detector/
├── .github/
│   └── workflows/
│       └── tests.yml
├── data/
│   └── .gitkeep
├── tests/
│   └── test_main.py
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```
