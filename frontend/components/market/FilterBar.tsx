"use client";

import { Search } from "lucide-react";

export function FilterBar({
  keyword,
  minScore,
  sector,
  concept,
  grade,
  pool,
  sortBy,
  sectors,
  concepts,
  onKeywordChange,
  onMinScoreChange,
  onSectorChange,
  onConceptChange,
  onGradeChange,
  onPoolChange,
  onSortByChange
}: {
  keyword: string;
  minScore: number;
  sector: string;
  concept: string;
  grade: string;
  pool: string;
  sortBy: string;
  sectors: string[];
  concepts: string[];
  onKeywordChange: (value: string) => void;
  onMinScoreChange: (value: number) => void;
  onSectorChange: (value: string) => void;
  onConceptChange: (value: string) => void;
  onGradeChange: (value: string) => void;
  onPoolChange: (value: string) => void;
  onSortByChange: (value: string) => void;
}) {
  const pools = [
    ["strong", "强势股"],
    ["limit_up", "涨停池"],
    ["all", "全部候选"]
  ];

  return (
    <div className="flex flex-wrap items-center gap-2 border-b border-line bg-panel px-4 py-2">
      {pools.map(([value, label]) => (
        <button
          key={value}
          onClick={() => onPoolChange(value)}
          className={`h-8 rounded border px-3 text-xs ${pool === value ? "border-rise bg-red-50 text-rise" : "border-line bg-white text-slate-600"}`}
        >
          {label}
        </button>
      ))}
      <label className="ml-auto flex h-8 items-center gap-2 rounded border border-line bg-white px-2 text-xs text-slate-500">
        <Search size={14} />
        <input
          value={keyword}
          onChange={(event) => onKeywordChange(event.target.value)}
          placeholder="代码/名称"
          className="w-24 outline-none sm:w-36"
        />
      </label>
      <select
        className="h-8 rounded border border-line bg-white px-2 text-xs"
        value={minScore}
        onChange={(event) => onMinScoreChange(Number(event.target.value))}
      >
        <option value={0}>全部分数</option>
        <option value={70}>70+</option>
        <option value={75}>75+</option>
        <option value={80}>80+</option>
      </select>
      <select className="h-8 rounded border border-line bg-white px-2 text-xs" value={sector} onChange={(event) => onSectorChange(event.target.value)}>
        <option value="">全部板块</option>
        {sectors.map((item) => (
          <option key={item} value={item}>{item}</option>
        ))}
      </select>
      <select className="h-8 rounded border border-line bg-white px-2 text-xs" value={concept} onChange={(event) => onConceptChange(event.target.value)}>
        <option value="">全部题材</option>
        {concepts.map((item) => (
          <option key={item} value={item}>{item}</option>
        ))}
      </select>
      <select className="h-8 rounded border border-line bg-white px-2 text-xs" value={grade} onChange={(event) => onGradeChange(event.target.value)}>
        <option value="">全部等级</option>
        {["S", "A", "B", "C", "Risk"].map((item) => (
          <option key={item} value={item}>{item}</option>
        ))}
      </select>
      <select className="h-8 rounded border border-line bg-white px-2 text-xs" value={sortBy} onChange={(event) => onSortByChange(event.target.value)}>
        <option value="total_score">总分排序</option>
        <option value="auction">竞价抢筹</option>
        <option value="theme">题材发酵</option>
        <option value="limit_up">涨停生态</option>
        <option value="volume_price">量价关系</option>
        <option value="sector">板块强度</option>
        <option value="capital">资金行为</option>
      </select>
    </div>
  );
}
