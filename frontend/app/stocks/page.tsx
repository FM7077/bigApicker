"use client";

import { Suspense } from "react";
import { useSearchParams } from "next/navigation";
import StockDetailView from "@/components/market/StockDetailView";

export default function StockPage() {
  return (
    <Suspense fallback={<main className="min-h-screen bg-slate-100 p-4 text-sm text-slate-500">加载个股详情...</main>}>
      <StockPageInner />
    </Suspense>
  );
}

function StockPageInner() {
  const search = useSearchParams();
  const code = search.get("code") ?? "";
  return <StockDetailView code={code} />;
}
