export function formatPercent(value: number) {
  return `${value > 0 ? "+" : ""}${value.toFixed(2)}%`;
}

export function formatPrice(value: number) {
  return `¥${value.toFixed(2)}`;
}

export function formatAmount(value: number) {
  return `${value.toFixed(1)}亿`;
}

export function factorLabel(key: string) {
  const labels: Record<string, string> = {
    auction: "竞价抢筹",
    theme: "题材发酵",
    limit_up: "涨停生态",
    volume_price: "量价关系",
    sector: "板块强度",
    capital: "资金行为"
  };
  return labels[key] || key;
}
