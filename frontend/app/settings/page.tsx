"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, Download } from "lucide-react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "";

const labels: Record<string, string> = {
  auction: "竞价抢筹",
  theme: "题材发酵",
  limit_up: "涨停生态",
  volume_price: "量价关系",
  sector: "板块强度",
  capital: "资金行为"
};

export default function SettingsPage() {
  const [weights, setWeights] = useState<Record<string, number>>({});
  const [watchlist, setWatchlist] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    fetch(`${API_BASE}/api/settings/scoring`).then((res) => res.json()).then((data) => setWeights(data.weights ?? {}));
    fetch(`${API_BASE}/api/watchlist`).then((res) => res.json()).then((data) => setWatchlist((data.codes ?? []).join("\n")));
  }, []);

  async function saveWeights() {
    await fetch(`${API_BASE}/api/settings/scoring`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ weights })
    });
    setMessage("评分权重已保存");
  }

  async function saveWatchlist() {
    await fetch(`${API_BASE}/api/watchlist`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ codes: watchlist.split(/\s+/).filter(Boolean) })
    });
    setMessage("自选股已保存");
  }

  return (
    <main className="min-h-screen bg-slate-100 p-4">
      <Link href="/" className="inline-flex items-center gap-2 text-sm text-rise">
        <ArrowLeft size={16} />
        返回首页
      </Link>
      <div className="mt-4 grid gap-4 lg:grid-cols-2">
        <section className="border border-line bg-panel p-4">
          <h1 className="text-lg font-semibold">评分权重</h1>
          <div className="mt-4 space-y-3">
            {Object.entries(labels).map(([key, label]) => (
              <label key={key} className="grid grid-cols-[88px_1fr_64px] items-center gap-3 text-sm">
                <span>{label}</span>
                <input
                  type="range"
                  min={0}
                  max={1}
                  step={0.01}
                  value={weights[key] ?? 0}
                  onChange={(event) => setWeights((current) => ({ ...current, [key]: Number(event.target.value) }))}
                />
                <input
                  className="h-8 border border-line px-2"
                  type="number"
                  min={0}
                  max={1}
                  step={0.01}
                  value={weights[key] ?? 0}
                  onChange={(event) => setWeights((current) => ({ ...current, [key]: Number(event.target.value) }))}
                />
              </label>
            ))}
          </div>
          <button className="mt-4 h-9 rounded border border-line bg-white px-4 text-sm hover:bg-muted" onClick={saveWeights}>
            保存权重
          </button>
        </section>

        <section className="border border-line bg-panel p-4">
          <h2 className="text-lg font-semibold">自选股池</h2>
          <textarea
            className="mt-4 h-48 w-full border border-line p-3 text-sm"
            placeholder="每行一个代码，例如 600969.SH"
            value={watchlist}
            onChange={(event) => setWatchlist(event.target.value)}
          />
          <div className="mt-4 flex flex-wrap gap-2">
            <button className="h-9 rounded border border-line bg-white px-4 text-sm hover:bg-muted" onClick={saveWatchlist}>
              保存自选股
            </button>
            <a className="inline-flex h-9 items-center gap-2 rounded border border-line bg-white px-4 text-sm hover:bg-muted" href="/api/export/rankings.csv">
              <Download size={16} />
              导出 CSV
            </a>
          </div>
        </section>
      </div>
      {message ? <div className="mt-4 border border-line bg-panel p-3 text-sm text-fall">{message}</div> : null}
    </main>
  );
}
