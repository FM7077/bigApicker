"use client";

import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { FilterBar } from "@/components/market/FilterBar";
import { FactorRadar } from "@/components/market/FactorRadar";
import { HotStockCards } from "@/components/market/HotStockCards";
import { MarketHeader } from "@/components/market/MarketHeader";
import { SectorHeatList } from "@/components/market/SectorHeatList";
import { StockRankingTable } from "@/components/market/StockRankingTable";
import { getHotSectors, getMarketOverview, getRankings } from "@/lib/api";

export default function Home() {
  const [tradeDate, setTradeDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [keyword, setKeyword] = useState("");
  const [minScore, setMinScore] = useState(0);
  const [sector, setSector] = useState("");
  const [concept, setConcept] = useState("");
  const [grade, setGrade] = useState("");
  const [pool, setPool] = useState("strong");
  const [sortBy, setSortBy] = useState("total_score");

  const overview = useQuery({
    queryKey: ["overview", tradeDate],
    queryFn: () => getMarketOverview(tradeDate)
  });
  const rankings = useQuery({
    queryKey: ["rankings", tradeDate, minScore, keyword, sector, concept, grade, pool, sortBy],
    queryFn: () => getRankings({ date: tradeDate, minScore, keyword, sector, concept, grade, pool, sortBy })
  });
  const sectors = useQuery({
    queryKey: ["sectors", tradeDate],
    queryFn: () => getHotSectors(tradeDate)
  });

  const isRefreshing = overview.isFetching || rankings.isFetching || sectors.isFetching;
  const items = rankings.data ?? [];
  const sectorItems = sectors.data ?? [];
  const sectorNames = sectorItems.map((item) => item.name);
  const conceptNames = Array.from(new Set(items.flatMap((item) => item.concepts))).sort();
  const errorText = useMemo(() => {
    if (overview.error || rankings.error || sectors.error) return "接口连接失败，请确认后端服务已启动。";
    return "";
  }, [overview.error, rankings.error, sectors.error]);

  function refreshAll() {
    overview.refetch();
    rankings.refetch();
    sectors.refetch();
  }

  return (
    <main className="min-h-screen bg-slate-100">
      <MarketHeader
        overview={overview.data}
        tradeDate={tradeDate}
        onTradeDateChange={setTradeDate}
        onRefresh={refreshAll}
        isRefreshing={isRefreshing}
      />
      <FilterBar
        keyword={keyword}
        minScore={minScore}
        sector={sector}
        concept={concept}
        grade={grade}
        pool={pool}
        sortBy={sortBy}
        sectors={sectorNames}
        concepts={conceptNames}
        onKeywordChange={setKeyword}
        onMinScoreChange={setMinScore}
        onSectorChange={setSector}
        onConceptChange={setConcept}
        onGradeChange={setGrade}
        onPoolChange={setPool}
        onSortByChange={setSortBy}
      />
      {errorText ? <div className="mx-4 mt-3 border border-red-200 bg-red-50 px-3 py-2 text-sm text-rise">{errorText}</div> : null}
      <div className="grid gap-3 p-4 xl:grid-cols-[minmax(0,1fr)_360px]">
        <StockRankingTable data={items} isLoading={rankings.isLoading} />
        <aside className="grid gap-3">
          <FactorRadar items={items} />
          <SectorHeatList sectors={sectorItems} />
        </aside>
      </div>
      <HotStockCards items={items} />
    </main>
  );
}
