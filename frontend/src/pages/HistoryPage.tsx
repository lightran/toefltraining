import { useEffect, useState } from "react";

import { fetchHistory } from "../api/client";
import { HistoryTable } from "../components/HistoryTable";
import type { HistoryItem } from "../types/api";

export function HistoryPage() {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchHistory().then(setItems).catch((requestError) => {
      setError(requestError instanceof Error ? requestError.message : "Unable to load history.");
    });
  }, []);

  return (
    <section className="page-grid">
      <div className="hero-card compact">
        <div>
          <p className="eyebrow">Recent work</p>
          <h2>Attempt history</h2>
          <p>Track recurring mistakes across advanced sentence structures and time pressure.</p>
        </div>
      </div>
      {error ? <p className="error-banner">{error}</p> : null}
      <HistoryTable items={items} />
    </section>
  );
}
