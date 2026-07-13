import { useEffect, useState } from "react";
import Header from "./components/Header";
import Hero from "./components/Hero";
import Recommendations from "./components/Recommendations";
import ProductGrid from "./components/ProductGrid";
import InsightsDashboard from "./components/InsightsDashboard";
import { api } from "./api";

export default function App() {
  const [tab, setTab] = useState("store");
  const [products, setProducts] = useState([]);
  const [users, setUsers] = useState([]);
  const [activeUserId, setActiveUserId] = useState(null);
  const [recs, setRecs] = useState([]);
  const [cacheInfo, setCacheInfo] = useState(null);
  const [liveLoading, setLiveLoading] = useState(true);
  const [cart, setCart] = useState([]);
  const [simulation, setSimulation] = useState(null);
  const [cacheStats, setCacheStats] = useState(null);

  useEffect(() => {
    api.getProducts().then((d) => setProducts(d.products)).catch(() => {});
    api.getUsers().then((d) => {
      setUsers(d.users);
      if (d.users.length) setActiveUserId(d.users[0].id);
    }).catch(() => {});
  }, []);

  useEffect(() => {
    if (!activeUserId) return;
    setLiveLoading(true);
    api
      .getRecommendations(activeUserId, "llm", 4)
      .then((d) => {
        setRecs(d.recommendations);
        setCacheInfo(d.cache);
        setLiveLoading(false);
      })
      .catch(() => setLiveLoading(false));
  }, [activeUserId]);

  useEffect(() => {
    if (tab !== "insights") return;
    api.getSimulation().then(setSimulation).catch(() => {});
    api.getCacheStats().then(setCacheStats).catch(() => {});
  }, [tab, recs]);

  const activeUser = users.find((u) => u.id === activeUserId);

  const addToCart = (product) => setCart((c) => [...c, product]);

  return (
    <div className="app-shell">
      <Header tab={tab} setTab={setTab} cartCount={cart.length} />

      {tab === "store" && (
        <>
          <Hero
            users={users}
            activeUser={activeUser}
            setActiveUserId={setActiveUserId}
            liveRec={recs[0]}
            liveLoading={liveLoading}
          />
          <Recommendations recs={recs} cacheInfo={cacheInfo} onAdd={addToCart} />
          <ProductGrid products={products} onAdd={addToCart} />
        </>
      )}

      {tab === "insights" && (
        <InsightsDashboard simulation={simulation} cacheStats={cacheStats} />
      )}
    </div>
  );
}
