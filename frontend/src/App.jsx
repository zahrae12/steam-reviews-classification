import { useState } from "react";
import "./App.css";

function App() {
  const [review, setReview] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleAnalyze = async () => {
    if (!review.trim()) return;

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch("http://127.0.0.1:8000/predict", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ review }),
      });

      if (!response.ok) {
        throw new Error("Unable to analyze the review. Please try again.");
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(
        err.message === "Failed to fetch"
          ? "Cannot connect to the API. Make sure the backend is running."
          : err.message
      );
    } finally {
      setLoading(false);
    }
  };

  const isRecommended = result?.label === "Recommended";

  return (
    <div className="app">
      <header className="navbar">
        <div className="brand">
          <div className="brand-icon">S</div>
          <span>Steam<span className="brand-light">Lens</span></span>
        </div>
        <span className="nav-label">REVIEW ANALYZER</span>
      </header>

      <main className="main-content">
        <section className="hero">
          <div className="eyebrow">
            <span className="status-dot"></span>
            AI-POWERED REVIEW ANALYSIS
          </div>

          <h1>
            Understand what players
            <br />
            <span>really think.</span>
          </h1>

          <p className="subtitle">
            Analyze a Steam review and discover whether it expresses a
            positive or negative recommendation.
          </p>
        </section>

        <section className="analyzer-card">
          <div className="card-heading">
            <div>
              <h2>Analyze a review</h2>
              <p>Paste a Steam review below to get started.</p>
            </div>
            <div className="card-icon">✦</div>
          </div>

          <textarea
            value={review}
            onChange={(e) => {
              setReview(e.target.value);
              setResult(null);
              setError("");
            }}
            placeholder="I absolutely love this game! The gameplay is amazing..."
            maxLength={5000}
          />

          <div className="input-footer">
            <span>Enter an English Steam review</span>
            <span>{review.length}/5000</span>
          </div>

          <button
            className="analyze-button"
            onClick={handleAnalyze}
            disabled={!review.trim() || loading}
          >
            {loading ? (
              <>
                <span className="spinner"></span>
                Analyzing...
              </>
            ) : (
              <>
                Analyze review
                <span>→</span>
              </>
            )}
          </button>

          {error && (
            <div className="error-message">
              {error}
            </div>
          )}

          {result && (
            <div
              className={`result-card ${isRecommended ? "positive" : "negative"
                }`}
            >
              <div className="result-top">
                <div>
                  <span className="result-label">PREDICTION RESULT</span>
                  <h3>{result.label}</h3>
                </div>

                <div className="result-symbol">
                  {isRecommended ? "✓" : "✕"}
                </div>
              </div>

              <p>
                {isRecommended
                  ? "The model predicts that this review recommends the game."
                  : "The model predicts that this review does not recommend the game."}
              </p>

              <div className="score-row">
                <span>SVM decision score</span>
                <strong>{Number(result.score).toFixed(4)}</strong>
              </div>
            </div>
          )}
        </section>

        <section className="info-section">
          <div className="info-item">
            <span className="info-number">01</span>
            <div>
              <h3>Paste a review</h3>
              <p>Use text from a Steam game review.</p>
            </div>
          </div>

          <div className="info-item">
            <span className="info-number">02</span>
            <div>
              <h3>Run the analysis</h3>
              <p>Our trained NLP model processes the text.</p>
            </div>
          </div>

          <div className="info-item">
            <span className="info-number">03</span>
            <div>
              <h3>Get your result</h3>
              <p>See whether the review recommends the game.</p>
            </div>
          </div>
        </section>

        <footer>
          Powered by TF-IDF & LinearSVC
          <span> · </span>
          Steam Reviews Classification
        </footer>
      </main>
    </div>
  );
}

export default App;