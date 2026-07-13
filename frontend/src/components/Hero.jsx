export default function Hero({ users, activeUser, setActiveUserId, liveRec, liveLoading }) {
  return (
    <section className="hero">
      <div>
        <h1>Recommendations that explain themselves.</h1>
        <p>
          Every product shown below is picked and justified in real time by an
          LLM reading this shopper's own browsing and purchase history — not
          a fixed "customers also bought" list. Switch shoppers to see the
          picks change.
        </p>
        <div className="user-switcher">
          {users.map((u) => (
            <button
              key={u.id}
              className={`user-chip focus-ring ${activeUser?.id === u.id ? "active" : ""}`}
              onClick={() => setActiveUserId(u.id)}
            >
              {u.name.replace("Guest — ", "")}
            </button>
          ))}
        </div>
      </div>

      <div className="live-rec-card">
        <div className="live-rec-label">
          <span className="live-dot" aria-hidden="true" />
          Live pick for {activeUser ? activeUser.name.replace("Guest — ", "") : "…"}
        </div>
        {liveLoading && <p className="empty-note">Asking the model for a pick…</p>}
        {!liveLoading && liveRec && (
          <>
            <p className="live-rec-product">{liveRec.name}</p>
            <p className="live-rec-reason">“{liveRec.reason}”</p>
          </>
        )}
        {!liveLoading && !liveRec && <p className="empty-note">No pick available yet.</p>}
      </div>
    </section>
  );
}
