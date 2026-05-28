import { existsSync, readFileSync } from "node:fs";

const required = [
  "app/page.tsx",
  "app/login/page.tsx",
  "app/settings/page.tsx",
  "app/stocks/page.tsx",
  "components/market/StockRankingTable.tsx",
  "components/market/StockDetailView.tsx",
  "components/market/FactorRadar.tsx"
];

for (const file of required) {
  if (!existsSync(file)) {
    throw new Error(`Missing frontend file: ${file}`);
  }
}

const page = readFileSync("app/page.tsx", "utf8");
for (const text of ["MarketHeader", "StockRankingTable", "FactorRadar", "HotStockCards"]) {
  if (!page.includes(text)) {
    throw new Error(`Home page missing ${text}`);
  }
}

console.log("frontend smoke ok");
