export default function Recommendations({ recs, cacheInfo, onAdd }) {
  return (
    <section>
      <div className="section-heading">
        <h2>Recommended for you</h2>
        {cacheInfo && (
          <span className="meta">
            {cacheInfo.hit ? (
              <span className="tag-hit">cache hit</span>
            ) : (
              <span className="tag-miss">cache miss</span>
            )}{" "}
            · {cacheInfo.latency_ms}ms
          </span>
        )}
      </div>
      <div className="rec-strip">
        {recs.map((r) => (
          <div className="rec-card" key={r.id}>
            <div className="cat">{r.category}</div>
            <h3>{r.name}</h3>
            <div className="row">
              <span className="price">${r.price.toFixed(2)}</span>
              <button className="add-btn focus-ring" onClick={() => onAdd(r)}>
                Add
              </button>
            </div>
            <p className="rec-why">Why: {r.reason}</p>
          </div>
        ))}
        {recs.length === 0 && <p className="empty-note">Loading recommendations…</p>}
      </div>
    </section>
  );
}
