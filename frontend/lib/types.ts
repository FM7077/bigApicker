export type ScoreFactors = {
  auction: number;
  theme: number;
  limit_up: number;
  volume_price: number;
  sector: number;
  capital: number;
};

export type StockRankingItem = {
  rank: number;
  code: string;
  name: string;
  total_score: number;
  latest_price: number;
  pct_change: number;
  sector: string;
  concepts: string[];
  grade: string;
  factors: ScoreFactors;
  first_limit_time?: string | null;
  consecutive_limit_count: number;
  break_limit_count: number;
  volume_ratio?: number | null;
  reason: string;
};

export type StockDetail = StockRankingItem & {
  recent_scores: number[];
  kline: Array<{
    date: string;
    open?: number;
    close?: number;
    high?: number;
    low?: number;
  }>;
};

export type AnalysisResult = {
  summary: string;
  bullish_points: string[];
  risk_points: string[];
  concept_chain: string[];
  score_explanation: string;
  confidence: number;
  disclaimer: string;
};

export type MarketOverview = {
  trade_date: string;
  status: string;
  updated_at: string;
  up_count: number;
  down_count: number;
  limit_up_count: number;
  limit_down_count: number;
  break_limit_rate: number;
  total_amount_billion: number;
  data_status: string;
};

export type SectorHeat = {
  name: string;
  pct_change: number;
  heat_score: number;
  limit_up_count: number;
  stock_count: number;
};
