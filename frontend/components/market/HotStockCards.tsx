"use client";

import type { StockRankingItem } from "@/lib/types";
import { formatPercent, formatPrice } from "@/lib/format";

export function HotStockCards({ items }: { items: StockRankingItem[] }) {
  return (
    <section className="border-t border-line bg-panel px-4 py-3">
      <div className="mb-2 flex items-center justify-between">
        <h2 className="text-sm font-semibold text-ink">强势股卡片</h2>
        <span className="text-xs text-slate-500">涨停/接近涨停候选</span>
      </div>
      <div className="flex gap-3 overflow-x-auto pb-1">
        {items.map((item) => (
          <article
            key={item.code}
            className={`min-w-64 border bg-white p-3 ${item.grade === "A" ? "border-l-4 border-l-rise" : "border-line border-l-4 border-l-amber"}`}
          >
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="text-xs text-slate-500">#{item.rank} {item.code}</div>
                <h3 className="mt-1 text-base font-semibold">{item.name}</h3>
              </div>
              <div className="text-right text-2xl font-bold text-rise">{item.total_score.toFixed(1)}</div>
            </div>
            <div className="mt-2 flex flex-wrap gap-1">
              <span className="bg-purple-50 px-2 py-1 text-[11px] text-purple-700">{item.sector}</span>
              <span className="bg-red-50 px-2 py-1 text-[11px] text-rise">{item.grade}</span>
            </div>
            <div className="mt-3 grid grid-cols-3 gap-2 text-xs">
              <div>
                <div className="text-slate-500">收盘</div>
                <div className="font-medium">{formatPrice(item.latest_price)}</div>
              </div>
              <div>
                <div className="text-slate-500">涨幅</div>
                <div className="font-medium text-rise">{formatPercent(item.pct_change)}</div>
              </div>
              <div>
                <div className="text-slate-500">量比</div>
                <div className="font-medium">{item.volume_ratio?.toFixed(2) ?? "-"}</div>
              </div>
            </div>
            <p className="mt-3 line-clamp-2 text-xs leading-5 text-slate-600">{item.reason}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
