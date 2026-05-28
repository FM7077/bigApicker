"use client";

import { PolarAngleAxis, PolarGrid, PolarRadiusAxis, Radar, RadarChart, ResponsiveContainer, Tooltip } from "recharts";
import type { StockRankingItem } from "@/lib/types";
import { factorLabel } from "@/lib/format";

export function FactorRadar({ items }: { items: StockRankingItem[] }) {
  const top = items.slice(0, 5);
  const keys = ["auction", "theme", "limit_up", "volume_price", "sector", "capital"] as const;
  const data = keys.map((key) => {
    const row: Record<string, string | number> = { factor: factorLabel(key) };
    top.forEach((item) => {
      row[item.name] = item.factors[key];
    });
    return row;
  });

  return (
    <section className="border border-line bg-panel p-3">
      <div className="mb-2 flex items-center justify-between">
        <h2 className="text-sm font-semibold text-ink">TOP 5 因子分布</h2>
        <span className="text-xs text-slate-500">{top.length} 只</span>
      </div>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart data={data}>
            <PolarGrid />
            <PolarAngleAxis dataKey="factor" tick={{ fontSize: 11 }} />
            <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 10 }} />
            <Tooltip />
            {top.map((item, index) => (
              <Radar
                key={item.code}
                dataKey={item.name}
                stroke={["#4f6fb5", "#7ab7e8", "#d94b3d", "#ef9a9a", "#64a68d"][index]}
                fill={["#4f6fb5", "#7ab7e8", "#d94b3d", "#ef9a9a", "#64a68d"][index]}
                fillOpacity={0.16}
              />
            ))}
          </RadarChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
