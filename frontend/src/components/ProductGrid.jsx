import { useMemo, useState } from "react";

export default function ProductGrid({ products, onAdd }) {
  const [activeCat, setActiveCat] = useState("all");

  const categories = useMemo(
    () => ["all", ...new Set(products.map((p) => p.category))],
    [products]
  );

  const filtered =
    activeCat === "all" ? products : products.filter((p) => p.category === activeCat);

  return (
    <section>
      <div className="section-heading">
        <h2>Full catalog</h2>
        <span className="meta">{filtered.length} items</span>
      </div>
      <div className="filter-row">
        {categories.map((c) => (
          <button
            key={c}
            className={`filter-chip focus-ring ${activeCat === c ? "active" : ""}`}
            onClick={() => setActiveCat(c)}
          >
            {c}
          </button>
        ))}
      </div>
      <div className="product-grid">
        {filtered.map((p) => (
          <div className="product-card" key={p.id}>
            <div className="cat">{p.category}</div>
            <h3>{p.name}</h3>
            <p className="desc">{p.description}</p>
            <div className="row">
              <span className="price">${p.price.toFixed(2)}</span>
              <button className="add-btn focus-ring" onClick={() => onAdd(p)}>
                Add
              </button>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
