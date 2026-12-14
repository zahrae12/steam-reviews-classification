
from app.predict import (
    tfidf,
    model,
    clean_review,
    THRESHOLD
)

errors = [
    "This game deserves a 0 out of 10.",
    "I don't think this game is worth buying.",
    "Great graphics, but terrible gameplay.",
    "I love the soundtrack, but I cannot recommend this game."
]

feature_names = tfidf.get_feature_names_out()
coefficients = model.coef_[0]

for review in errors:
    cleaned = clean_review(review)
    features = tfidf.transform([cleaned])

    # Contribution of each feature to the SVM decision score
    contributions = features.multiply(coefficients).tocoo()

    ranked = sorted(
        zip(
            [feature_names[i] for i in contributions.col],
            contributions.data
        ),
        key=lambda x: x[1]
    )

    print("\n" + "=" * 65)
    print("REVIEW:", review)

    print("\nFeatures pushing toward RECOMMENDED:")
    for word, value in ranked[:8]:
        print(f"{word:25s} {value:.4f}")

    print("\nFeatures pushing toward NOT RECOMMENDED:")
    for word, value in reversed(ranked[-8:]):
        print(f"{word:25s} {value:.4f}")

    score = float(model.decision_function(features)[0])

    print(f"\nDecision score: {score:.4f}")
    print(f"Threshold: {THRESHOLD:.4f}")
