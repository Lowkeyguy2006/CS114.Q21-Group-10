import sys
import os

# Add the backend app to path
sys.path.append(os.path.join(os.path.dirname(__file__), "app"))

from app.detector.predict import predict_depression

texts = [
    "I feel so sad and lonely",
    "I want to die, everything is hopeless",
    "I'm feeling completely fine today, I love my life!"
]

for t in texts:
    level, tag, prob = predict_depression(t)
    print(f"Text: {t}")
    print(f"Level: {level} | Tag: {tag} | Probability: {prob:.4f}")
    print("-" * 50)
