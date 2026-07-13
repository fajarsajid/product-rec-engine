import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid,
} from "recharts";

export default function InsightsDashboard({ simulation, cacheStats }) {
  if (!simulation) {
    return <p className="empty-note">Loading simulation results…</p>;
  }

  const chartData = simulation.category_breakdown.map((c) => ({
    category: c.category,
    Popularity: +(c.popularity * 100).toFixed(1),
    "LLM personalized": +(c.llm_personalized * 100).toFixed(1),
  }));

  return (
    <section>
      <div className="section-heading">
        <h2>Popularity vs. LLM-personalized: simulated A/B result</h2>
        <span className="meta">{simulation.n_users} synthetic shoppers</span>
      </div>

      <div className="insights-grid">
        <div className="card">
          <div className="stat-row">
            <div className="stat">
              <div className="num">{(simulation.popularity_conversion_rate * 100).toFixed(1)}%</div>
              <div className="label">Popularity-based conversion</div>
            </div>
            <div className="stat">
              <div className="num">{(simulation.llm_personalized_conversion_rate * 100).toFixed(1)}%</div>
              <div className="label">LLM-personalized conversion</div>
            </div>
            <div className="stat">
              <div className="num lift-num">+{simulation.simulated_lift_pct}%</div>
              <div className="label">Simulated relative lift</div>
            </div>
          </div>

          <div style={{ width: "100%", height: 260, marginTop: 12 }}>
            <ResponsiveContainer>
              <BarChart data={chartData} barGap={4}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e2da" />
                <XAxis dataKey="category" tick={{ fontSize: 12, fill: "#5c5a52" }} />
                <YAxis
                  tick={{ fontSize: 12, fill: "#5c5a52" }}
                  label={{ value: "conversion %", angle: -90, position: "insideLeft", fontSize: 11, fill: "#5c5a52" }}
                />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="Popularity" fill="#33327d" radius={[4, 4, 0, 0]} />
                <Bar dataKey="LLM personalized" fill="#166534" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <p className="methodology">{simulation.methodology}</p>
        </div>

        <div className="card">
          <div className="section-heading">
            <h2 style={{ fontSize: 18 }}>Recommendation cache</h2>
          </div>
          {cacheStats ? (
            <>
              <div className="stat-row">
                <div className="stat">
                  <div className="num">{(cacheStats.hit_rate * 100).toFixed(0)}%</div>
                  <div className="label">Hit rate</div>
                </div>
                <div className="stat">
                  <div className="num">{cacheStats.hits}</div>
                  <div className="label">Hits</div>
                </div>
                <div className="stat">
                  <div className="num">{cacheStats.misses}</div>
                  <div className="label">Misses</div>
                </div>
              </div>
              <div className="cache-log">
                {cacheStats.recent_log.length === 0 && (
                  <p className="empty-note">No requests yet — browse the store to populate this.</p>
                )}
                {cacheStats.recent_log.map((entry, i) => (
                  <div className="cache-log-row" key={i}>
                    <span>{entry.key}</span>
                    <span className={entry.event === "hit" ? "tag-hit" : "tag-miss"}>
                      {entry.event}
                    </span>
                    <span>{entry.latency_ms}ms</span>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <p className="empty-note">Loading cache stats…</p>
          )}
        </div>
      </div>
    </section>
  );
}
