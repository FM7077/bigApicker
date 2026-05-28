"use client";

import Link from "next/link";
import { RefreshCw, Settings } from "lucide-react";
import type { MarketOverview } from "@/lib/types";
import { formatAmount } from "@/lib/format";

export function MarketHeader({
  overview,
  tradeDate,
  onTradeDateChange,
  onRefresh,
  isRefreshing
}: {
  overview?: MarketOverview;
  tradeDate: string;
  onTradeDateChange: (value: string) => void;
  onRefresh: () => void;
  isRefreshing: boolean;
}) {
  const metrics = [
    ["上涨", overview?.up_count ?? 0],
    ["下跌", overview?.down_count ?? 0],
    ["涨停", overview?.limit_up_count ?? 0],
    ["跌停", overview?.limit_down_count ?? 0],
    ["炸板率", `${overview?.break_limit_rate ?? 0}%`],
    ["成交额", formatAmount(overview?.total_amount_billion ?? 0)]
  ];

  return (
    <header className="border-b border-line bg-panel px-4 py-3">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold text-ink">BigAPicker</h1>
          <p className="mt-1 text-xs text-slate-500">
            {overview?.status ?? "loading"} · {overview?.updated_at ?? "等待数据"} · {overview?.data_status ?? "mock"}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <input
            type="date"
            className="h-9 rounded border border-line bg-white px-2 text-sm"
            value={tradeDate}
            onChange={(event) => onTradeDateChange(event.target.value)}
          />
          <button
            className="inline-flex h-9 items-center gap-2 rounded border border-line bg-white px-3 text-sm hover:bg-muted"
            onClick={onRefresh}
          >
            <RefreshCw size={16} className={isRefreshing ? "animate-spin" : ""} />
            刷新
          </button>
          <Link
            className="inline-flex h-9 items-center gap-2 rounded border border-line bg-white px-3 text-sm hover:bg-muted"
            href="/settings"
            title="设置"
          >
            <Settings size={16} />
            设置
          </Link>
        </div>
      </div>
      <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-6">
        {metrics.map(([label, value]) => (
          <div key={label} className="border border-line bg-muted px-3 py-2">
            <div className="text-xs text-slate-500">{label}</div>
            <div className="mt-1 text-base font-semibold text-ink">{value}</div>
          </div>
        ))}
      </div>
    </header>
  );
}
