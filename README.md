# Steam Reviews Classification

A machine learning web application that classifies Steam game reviews into **Recommended** and **Not Recommended** categories using Natural Language Processing (NLP).

The project combines a TF-IDF feature extraction pipeline with a Linear Support Vector Classifier (LinearSVC), exposed through a FastAPI backend and a React frontend.

## Project Overview

The objective is to predict whether a Steam user recommends a game based on the textual content of their review.

The model was trained and evaluated on English reviews from six Steam games.

### Supported Games

- The Witcher 3: Wild Hunt
- Grand Theft Auto V
- PUBG: BATTLEGROUNDS
- Tom Clancy's Rainbow Six Siege
- Terraria
- Among Us

## Technologies

**Machine Learning and NLP**
- Python
- Pandas and NumPy
- Scikit-learn
- TF-IDF
- LinearSVC

**Backend**
- FastAPI
- Uvicorn
- Joblib

**Frontend**
- React
- Vite
- JavaScript
- CSS

## Dataset

The project uses Steam Reviews 2021 data.

After filtering for the six selected games, English-language reviews, and removing empty cleaned reviews, the final dataset contains **59,984 reviews**.

| Label | Meaning | Number of reviews |
|---|---|---:|
| 0 | Recommended | 51,797 |
| 1 | Not Recommended | 8,187 |
| **Total** | | **59,984** |

The dataset is imbalanced, with approximately 86.35% Recommended reviews and 13.65% Not Recommended reviews.

The dataset is not included in this repository.

## Machine Learning Pipeline

### 1. Text Preprocessing

The preprocessing pipeline includes:
- HTML entity decoding
- Lowercasing
- URL removal
- HTML tag removal
- Whitespace normalization

The same preprocessing function is applied during training and prediction.

### 2. Data Splitting

The dataset was divided into three subsets using stratified splitting based on game and recommendation label.

| Subset | Percentage | Number of reviews |
|---|---:|---:|
| Training | 70% | 41,988 |
| Validation | 15% | 8,998 |
| Testing | 15% | 8,998 |

### 3. Feature Extraction

TF-IDF Vectorization was used to transform textual reviews into numerical features.

Configuration:
- Unigrams and bigrams
- Maximum features: 50,000
- Minimum document frequency: 2
- Sublinear term frequency enabled

The vectorizer was fitted only on the training data.

### 4. Model Training

The selected classifier is LinearSVC with balanced class weights.

Hyperparameter tuning was performed using GridSearchCV.

Final configuration:
- Model: LinearSVC
- C: 0.1
- Class weight: balanced
- Maximum iterations: 10,000

### 5. Decision Threshold

A decision threshold was optimized using the validation set:

`0.18820729503107264`

This threshold is applied to the SVM decision scores to determine the final prediction.

Note: SVM decision scores are not probabilities.

## Model Evaluation

The final model was evaluated on the held-out test set of 8,998 reviews.

| Metric | Result |
|---|---:|
| Accuracy | 92.70% |
| F1-score (Not Recommended) | 0.73 |
| PR-AUC | 0.7877 |

### Confusion Matrix

| | Predicted Recommended | Predicted Not Recommended |
|---|---:|---:|
| Actual Recommended | 7,430 | 339 |
| Actual Not Recommended | 318 | 911 |

The model achieves strong overall accuracy while maintaining a reasonable balance in detecting the minority Not Recommended class.

### Error Analysis

A separate analysis of the held-out test errors identified several recurring challenges:

- Mixed opinions and contrasting aspects
- Negation and recommendation-related expressions
- Sarcasm and irony
- Numerical ratings
- Very short or ambiguous reviews
- Slang, spelling variations, and multilingual content

Performance also varied across games, indicating that review language and game-specific vocabulary can influence classification.

## Application Architecture

The application consists of three main components:

1. **React frontend:** Accepts user reviews and displays predictions.
2. **FastAPI backend:** Exposes the prediction endpoint and handles requests.
3. **ML prediction pipeline:** Loads the trained TF-IDF vectorizer and LinearSVC model to classify reviews.

```text
User
 |
 v
React Frontend
 |
 | POST /predict
 v
FastAPI Backend
 |
 v
Prediction Pipeline
 |
 +--> Text Preprocessing
 |
 +--> TF-IDF Vectorization
 |
 +--> LinearSVC Classification
 |
 v
Prediction Result
 |
 v
React Frontend
```

## Project Structure

```text
Stem_Reviews/
|
|-- app/
|   |-- main.py
|   |-- predict.py
|
|-- frontend/
|   |-- public/
|   |-- src/
|   |-- package.json
|   |-- package-lock.json
|
|-- models/
|   |-- config.json
|   |-- svm_model.pkl
|   |-- tfidf_vectorizer.pkl
|
|-- notebooks/
|   |-- week6_multigame.ipynb
|
|-- tests/
|   |-- inspect_errors.py
|   |-- test_error_analysis.py
|
|-- requirements.txt
|-- .gitignore
|-- README.md
```

## Installation and Execution

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/zahrae12/steam-reviews-classification.git
cd steam-reviews-classification
```

### 2. Set Up the Python Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```powershell
venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

### 3. Start the Backend

From the project root:

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

### 4. Start the Frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at:

http://localhost:5173

Make sure the backend is running before submitting reviews.

## API Endpoint

**POST** `/predict`

Request body:

```json
{
  "review": "This game is amazing! I really enjoyed playing it."
}
```

Example response:

```json
{
  "prediction": 0,
  "label": "Recommended",
  "score": -0.9028
}
```

The score is the LinearSVC decision score, not a probability.

## Limitations

- The model was trained on reviews from six selected games. Generalization to other games has not been established.
- Sarcasm, negation, mixed opinions, and numerical ratings remain challenging.
- The dataset contains imbalanced recommendation classes.
- The classifier predicts an overall recommendation label rather than identifying sentiment toward individual game aspects.

## Future Improvements

- Aspect-Based Sentiment Analysis (ABSA).
- More advanced contextual NLP models.
- Improved handling of sarcasm, negation, and numerical expressions.
- Evaluation on reviews from additional games.



