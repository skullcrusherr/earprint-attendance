export default function RecognitionResultCard({ result }) {
  if (!result) return null;

  const getStatusClass = (status) => {
    switch (status) {
      case "marked":
        return "status-badge status-marked";
      case "already_marked":
        return "status-badge status-already";
      case "review":
        return "status-badge status-review";
      default:
        return "status-badge status-unknown";
    }
  };

  const confidence =
    typeof result.confidence === "number"
      ? Math.min(Math.max(result.confidence, 0), 1)
      : 0;

  const topCandidate =
    Array.isArray(result.top_candidates) && result.top_candidates.length > 0
      ? result.top_candidates[0]
      : null;

  return (
    <div className="result-card">
      <h2>Recognition Result</h2>

      <div className="result-row">
        <span className="result-label">Message</span>
        <span>{result.message}</span>
      </div>

      <div className="result-row">
        <span className="result-label">Matched Name</span>
        <span>{result.matched_name || "Unknown"}</span>
      </div>

      <div className="result-row">
        <span className="result-label">Student ID</span>
        <span>{result.matched_student_id ?? "N/A"}</span>
      </div>

      <div className="result-row">
        <span className="result-label">Confidence</span>
        <span>{(confidence * 100).toFixed(2)}%</span>
      </div>

      <div className="result-row">
        <span className="result-label">Status</span>
        <span className={getStatusClass(result.status)}>{result.status}</span>
      </div>

      {topCandidate && (
        <div className="top-candidates">
          <h3>Top Recognized Result</h3>
          <div className="candidate-card">
            <div><strong>{topCandidate.student_name}</strong></div>
            <div>Student ID: {topCandidate.student_id}</div>
            <div>
              Best Similarity: {(Math.min(Math.max(topCandidate.best_similarity, 0), 1) * 100).toFixed(2)}%
            </div>
            <div>
              Avg Top-3 Similarity: {(Math.min(Math.max(topCandidate.avg_top3_similarity, 0), 1) * 100).toFixed(2)}%
            </div>
            <div>
              Final Score: {(Math.min(Math.max(topCandidate.final_score, 0), 1) * 100).toFixed(2)}%
            </div>
          </div>
        </div>
      )}
    </div>
  );
}