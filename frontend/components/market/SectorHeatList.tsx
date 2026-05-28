"use client";

import type { SectorHeat } from "@/lib/types";
import { formatPercent } from "@/lib/format";

export function SectorHeatList({ sectors }: { sectors: SectorHeat[] }) {
  return (
    <section className="border border-line bg-panel p-3">
      <h2 className="mb-2 text-sm font-semibold text-ink">板块热度</h2>
      <div className="space-y-2">
        {sectors.map((sector) => (
          <div key={sector.name}>
            <div className="flex items-center justify-between text-xs">
              <span className="font-medium">{sector.name}</span>
              <span className="text-rise">{formatPercent(sector.pct_change)}</span>
            </div>
            <div className="mt-1 h-2 bg-muted">
              <div className="h-2 bg-amber" style={{ width: `${sector.heat_score}%` }} />
            </div>
            <div className="mt-1 text-[11px] text-slate-500">
              涨停 {sector.limit_up_count} · 成分 {sector.stock_count}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
