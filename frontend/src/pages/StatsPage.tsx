import { useEffect, useState } from "react";

import { fetchStats } from "../api/client";
import type { StatsResponse } from "../types/api";

const EMPTY_STATS: StatsResponse = {
  total_attempts: 0,
  correct_rate: 0,
  average_time_seconds: 0,
  most_frequent_grammar_pattern_mistakes: [],
};

export function StatsPage() {
  const [stats, setStats] = useState<StatsResponse>(EMPTY_STATS);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchStats().then(setStats).catch((requestError) => {
      setError(requestError instanceof Error ? requestError.message : "Unable to load stats.");
    });
  }, []);

  return (
    <section className="page-grid">
      <div className="hero-card compact">
        <div>
          <p className="eyebrow">Performance snapshot</p>
          <h2>Accuracy and grammar trends</h2>
          <p>Use these metrics to see which advanced structures still break down under time pressure.</p>
        </div>
      </div>
      {error ? <p className="error-banner">{error}</p> : null}
      <div className="stats-grid">
        <article className="stat-card">
          <span>Total attempts</span>
          <strong>{stats.total_attempts}</strong>
        </article>
        <article className="stat-card">
          <span>Correct rate</span>
          <strong>{stats.correct_rate.toFixed(1)}%</strong>
        </article>
        <article className="stat-card">
          <span>Average time</span>
          <strong>{stats.average_time_seconds.toFixed(1)}s</strong>
        </article>
      </div>
      <section className="panel">
        <div className="panel-header">
          <h2>Most frequent grammar-pattern mistakes</h2>
        </div>
        {stats.most_frequent_grammar_pattern_mistakes.length === 0 ? (
          <p className="empty-state">No mistakes recorded yet.</p>
        ) : (
          <ul className="mistake-list">
            {stats.most_frequent_grammar_pattern_mistakes.map((item) => (
              <li key={item.grammar_pattern}>
                <span>{item.grammar_pattern}</span>
                <strong>{item.mistakes}</strong>
              </li>
            ))}
          </ul>
        )}
      </section>
    </section>
  );
}
