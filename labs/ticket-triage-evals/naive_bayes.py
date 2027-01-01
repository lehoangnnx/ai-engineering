"""Multinomial Naive Bayes, one head per prediction target."""
import math
import re
from collections import Counter
from unicodedata import normalize

from triage import DATA, LABELS, check_ids, read_rows


def tokens(text):
    return re.findall(r"\w+", normalize("NFC", text).casefold())


class NaiveBayes:
    """Add-one smoothing. Ignore terms unseen during training."""

    def __init__(self, examples, classes):
        self.classes = tuple(classes)
        self.documents = Counter()
        self.counts = {c: Counter() for c in self.classes}
        self.vocabulary = set()
        for text, target in examples:
            words = tokens(text)
            self.documents[target] += 1
            self.counts[target].update(words)
            self.vocabulary.update(words)
        if set(self.documents) != set(self.classes) or not self.vocabulary:
            raise ValueError("Training requires tokens and at least one document per class")
        self.denominator = {c: sum(counts.values()) + len(self.vocabulary)
                            for c, counts in self.counts.items()}

    def predict(self, text):
        words = [w for w in tokens(text) if w in self.vocabulary]

        def log_score(c):
            # The prior denominator is the same for every class.
            return math.log(self.documents[c]) + math.fsum(
                math.log((self.counts[c][w] + 1) / self.denominator[c]) for w in words
            )

        return max(self.classes, key=log_score)


def train_on_dev():
    items = read_rows(DATA / "dev.jsonl", inputs=True)
    gold = read_rows(DATA / "dev.gold.jsonl")
    check_ids(items, gold)

    def train(field, classes):
        examples = ((row["text"], gold[rid][field]) for rid, row in items.items())
        return NaiveBayes(examples, classes)

    router = train("label", LABELS)
    reviewer = train("requires_human", (False, True))

    def predict(text):
        return {"label": router.predict(text), "requires_human": reviewer.predict(text)}
    return predict
