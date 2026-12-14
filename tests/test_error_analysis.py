
from app.predict import predict_review
import sys
from pathlib import Path

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


# 0 = Recommended
# 1 = Not Recommended

reviews = [
    ("10/10, absolutely amazing game!", 0, "Numerical"),
    ("0/10, absolutely terrible game!", 1, "Numerical"),
    ("This game deserves a 10 out of 10.", 0, "Numerical"),
    ("This game deserves a 0 out of 10.", 1, "Numerical"),

    ("I do not recommend this game.", 1, "Negation"),
    ("I cannot recommend this game enough!", 0, "Negation"),
    ("I don't think this game is worth buying.", 1, "Negation"),
    ("This game is not bad at all.", 0, "Negation"),

    ("Great graphics, but terrible gameplay.", 1, "Mixed"),
    ("The gameplay is amazing despite the poor graphics.", 0, "Mixed"),
    ("I love the soundtrack, but I cannot recommend this game.", 1, "Mixed"),

    ("Amazing game!", 0, "Short"),
    ("Waste of money.", 1, "Short"),
    ("Not worth it.", 1, "Short"),

    ("I absolutely love this game. It is one of my favorites.", 0, "Clear"),
    ("This is the worst game I have ever played.", 1, "Clear"),
]

correct = 0

for review, expected, category in reviews:
    result = predict_review(review)
    predicted = result["prediction"]

    is_correct = predicted == expected
    correct += is_correct

    print(f"\nCategory: {category}")
    print(f"Review: {review}")
    print(f"Expected: {expected} | Predicted: {predicted}")
    print(f"Result: {'CORRECT' if is_correct else 'INCORRECT'}")
    print(f"Score: {result['score']:.4f}")

print("\n========== SUMMARY ==========")
print(f"Total reviews: {len(reviews)}")
print(f"Correct: {correct}")
print(f"Incorrect: {len(reviews) - correct}")
print(f"Accuracy: {correct / len(reviews) * 100:.2f}%")
