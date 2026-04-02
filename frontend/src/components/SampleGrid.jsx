export default function SampleGrid({ samples, onRemove }) {
  if (!samples.length) {
    return (
      <div className="empty-samples">
        No samples captured yet. Capture at least 3 ear images.
      </div>
    );
  }

  return (
    <div className="samples-grid">
      {samples.map((sample, index) => (
        <div key={index} className="sample-card">
          <img src={sample.preview} alt={`sample-${index}`} className="sample-image" />
          <button className="danger-btn" onClick={() => onRemove(index)}>
            Remove
          </button>
        </div>
      ))}
    </div>
  );
}