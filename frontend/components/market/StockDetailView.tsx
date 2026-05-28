"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useMutation, useQuery } from "@tanstack/react-query";
import {
  CartesianGrid,
  Line,
  LineChart,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import { ArrowLeft } from "lucide-react";
import { generateStockAnalysis, getStockAnalysis, getStockDetail } from "@/lib/api";
import { factorLabel, formatPercent, formatPrice } from "@/lib/format";

export default function StockDetailView({ code }: { code: string }) {
  const search = useSearchParams();
  const tradeDate = search.get("date") ?? new Date().toISOString().slice(0, 10);

  const detail = useQuery({
    queryKey: ["stock", code, tradeDate],
    queryFn: () => getStockDetail(code, tradeDate),
    enabled: Boolean(code)
  });
  const analysis = useQuery({
    queryKey: ["stock-analysis", code, tradeDate],
    queryFn: () => getStockAnalysis(code, tradeDate),
    enabled: Boolean(code)
  });
  const generateAnalysis = useMutation({
    mutationFn: () => generateStockAnalysis(code, tradeDate, true),
    onSuccess: () => analysis.refetch()
  });

  const stock = detail.data;
  const factorData = stock
    ? Object.entries(stock.factors).map(([key, value]) => ({ factor: factorLabel(key), value }))
    : [];
  const scoreData = stock?.recent_scores.map((value, index) => ({ index: index + 1, score: value })) ?? [];

  return (
    <main className="min-h-screen bg-slate-100 p-4">
      <Link href="/" className="inline-flex items-center gap-2 text-sm text-rise">
        <ArrowLeft size={16} />
        返回首页
      </Link>

      {!code ? (
        <div className="mt-4 border border-line bg-panel p-6 text-sm text-slate-500">缺少股票代码</div>
      ) : detail.isLoading ? (
        <div className="mt-4 border border-line bg-panel p-6 text-sm text-slate-500">加载个股详情...</div>
      ) : !stock ? (
        <div className="mt-4 border border-line bg-panel p-6 text-sm text-slate-500">未找到股票数据</div>
      ) : (
        <div className="mt-4 grid gap-4 xl:grid-cols-[minmax(0,1fr)_360px]">
          <section className="border border-line bg-panel p-4">
            <div className="flex flex-wrap items-start justify-between gap-3 border-b border-line pb-3">
              <div>
                <div className="text-sm text-slate-500">{stock.code} · {stock.sector}</div>
                <h1 className="mt-1 text-2xl font-semibold text-ink">{stock.name}</h1>
                <div className="mt-2 flex flex-wrap gap-1">
                  {stock.concepts.map((item) => (
                    <span key={item} className="bg-purple-50 px-2 py-1 text-xs text-purple-700">{item}</span>
                  ))}
                </div>
              </div>
              <div className="text-right">
                <div className="text-4xl font-bold text-rise">{stock.total_score.toFixed(1)}</div>
                <div className="mt-1 text-sm text-slate-500">等级 {stock.grade}</div>
              </div>
            </div>

            <div className="mt-4 grid grid-cols-2 gap-3 md:grid-cols-5">
              <Metric label="最新价" value={formatPrice(stock.latest_price)} />
              <Metric label="涨跌幅" value={formatPercent(stock.pct_change)} tone={stock.pct_change >= 0 ? "rise" : "fall"} />
              <Metric label="量比" value={stock.volume_ratio?.toFixed(2) ?? "-"} />
              <Metric label="首封" value={stock.first_limit_time ?? "-"} />
              <Metric label="连板" value={`${stock.consecutive_limit_count}`} />
            </div>

            <div className="mt-4 border border-line bg-slate-50 p-3 text-sm leading-6 text-slate-700">{stock.reason}</div>

            <div className="mt-4 grid gap-4 lg:grid-cols-2">
              <Panel title="评分因子">
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <RadarChart data={factorData}>
                      <PolarGrid />
                      <PolarAngleAxis dataKey="factor" tick={{ fontSize: 11 }} />
                      <PolarRadiusAxis domain={[0, 100]} tick={{ fontSize: 10 }} />
                      <Radar dataKey="value" stroke="#d94b3d" fill="#d94b3d" fillOpacity={0.18} />
                      <Tooltip />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>
              </Panel>
              <Panel title="历史评分">
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={scoreData}>
                      <CartesianGrid stroke="#e6e8ee" />
                      <XAxis dataKey="index" tick={{ fontSize: 11 }} />
                      <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Line type="monotone" dataKey="score" stroke="#c77722" strokeWidth={2} dot />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </Panel>
            </div>

            <Panel title="近期日线" className="mt-4">
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={stock.kline}>
                    <CartesianGrid stroke="#e6e8ee" />
                    <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Line type="monotone" dataKey="close" stroke="#15946b" strokeWidth={2} dot />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </Panel>
          </section>

          <aside className="grid content-start gap-4">
            <Panel title="GPT 摘要">
              <button
                className="mb-3 h-8 rounded border border-line bg-white px-3 text-xs text-slate-700 hover:bg-muted disabled:opacity-60"
                disabled={generateAnalysis.isPending}
                onClick={() => generateAnalysis.mutate()}
              >
                {generateAnalysis.isPending ? "生成中..." : "重新生成"}
              </button>
              {analysis.isLoading ? (
                <div className="text-sm text-slate-500">生成摘要...</div>
              ) : generateAnalysis.isError ? (
                <div className="text-sm text-rise">生成失败，请稍后重试。</div>
              ) : analysis.data ? (
                <div className="space-y-3 text-sm leading-6">
                  <p className="font-medium text-ink">{analysis.data.summary}</p>
                  <List title="强势点" items={analysis.data.bullish_points} />
                  <List title="风险点" items={analysis.data.risk_points} tone="risk" />
                  <p className="text-xs text-slate-500">{analysis.data.disclaimer}</p>
                </div>
              ) : (
                <div className="text-sm text-slate-500">暂无 GPT 摘要</div>
              )}
            </Panel>

            <Panel title="涨停生态">
              <div className="grid grid-cols-2 gap-2 text-sm">
                <Metric label="首封时间" value={stock.first_limit_time ?? "-"} />
                <Metric label="炸板次数" value={`${stock.break_limit_count}`} />
                <Metric label="连板高度" value={`${stock.consecutive_limit_count}`} />
                <Metric label="排名" value={`#${stock.rank ?? "-"}`} />
              </div>
            </Panel>
          </aside>
        </div>
      )}
    </main>
  );
}

function Panel({ title, children, className = "" }: { title: string; children: React.ReactNode; className?: string }) {
  return (
    <section className={`border border-line bg-panel p-3 ${className}`}>
      <h2 className="mb-3 text-sm font-semibold text-ink">{title}</h2>
      {children}
    </section>
  );
}

function Metric({ label, value, tone }: { label: string; value: string; tone?: "rise" | "fall" }) {
  return (
    <div className="border border-line bg-white p-3">
      <div className="text-xs text-slate-500">{label}</div>
      <div className={`mt-1 text-base font-semibold ${tone === "rise" ? "text-rise" : tone === "fall" ? "text-fall" : "text-ink"}`}>{value}</div>
    </div>
  );
}

function List({ title, items, tone }: { title: string; items: string[]; tone?: "risk" }) {
  return (
    <div>
      <div className="text-xs font-semibold text-slate-500">{title}</div>
      <ul className="mt-1 space-y-1">
        {items.map((item) => (
          <li key={item} className={tone === "risk" ? "text-amber" : "text-slate-700"}>{item}</li>
        ))}
      </ul>
    </div>
  );
}
