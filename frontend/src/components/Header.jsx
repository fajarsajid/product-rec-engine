export default function Header({ tab, setTab, cartCount }) {
  return (
    <header className="site-header">
      <div className="brand">
        <span className="brand-mark">Coast &amp; Field</span>
        <span className="brand-tag">rec engine demo</span>
      </div>
      <nav className="nav-tabs" role="tablist" aria-label="Sections">
        <button
          className={`nav-tab focus-ring ${tab === "store" ? "active" : ""}`}
          onClick={() => setTab("store")}
          role="tab"
          aria-selected={tab === "store"}
        >
          Store
        </button>
        <button
          className={`nav-tab focus-ring ${tab === "insights" ? "active" : ""}`}
          onClick={() => setTab("insights")}
          role="tab"
          aria-selected={tab === "insights"}
        >
          Insights
        </button>
      </nav>
      <div className="header-right">
        <div className="cart-pill">
          Cart <span className="cart-count">{cartCount}</span>
        </div>
      </div>
    </header>
  );
}
