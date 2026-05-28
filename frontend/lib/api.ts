import type { AnalysisResult, MarketOverview, SectorHeat, StockDetail, StockRankingItem } from "@/lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "";

async function request<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

async function post<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, { method: "POST", cache: "no-store" });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function getMarketOverview(date?: string) {
  const query = date ? `?date=${date}` : "";
  return request<MarketOverview>(`/api/market/overview${query}`);
}

export function getRankings(params: {
  date?: string;
  minScore?: number;
  sector?: string;
  concept?: string;
  grade?: string;
  keyword?: string;
  pool?: string;
  sortBy?: string;
}) {
  const search = new URLSearchParams();
  if (params.date) search.set("date", params.date);
  if (params.minScore) search.set("min_score", String(params.minScore));
  if (params.sector) search.set("sector", params.sector);
  if (params.concept) search.set("concept", params.concept);
  if (params.grade) search.set("grade", params.grade);
  if (params.keyword) search.set("keyword", params.keyword);
  if (params.pool) search.set("pool", params.pool);
  if (params.sortBy) search.set("sort_by", params.sortBy);
  const query = search.toString();
  return request<StockRankingItem[]>(`/api/rankings${query ? `?${query}` : ""}`);
}

export function getHotSectors(date?: string) {
  const query = date ? `?date=${date}` : "";
  return request<SectorHeat[]>(`/api/sectors/hot${query}`);
}

export function getStockDetail(code: string, date?: string) {
  const query = date ? `?date=${date}` : "";
  return request<StockDetail>(`/api/stocks/${code}${query}`);
}

export function getStockAnalysis(code: string, date?: string) {
  const query = date ? `?date=${date}` : "";
  return request<AnalysisResult>(`/api/analysis/stocks/${code}${query}`);
}

export function generateStockAnalysis(code: string, date?: string, force = false) {
  const search = new URLSearchParams();
  if (date) search.set("date", date);
  if (force) search.set("force", "true");
  const query = search.toString();
  return post<AnalysisResult>(`/api/analysis/stocks/${code}/generate${query ? `?${query}` : ""}`);
}
