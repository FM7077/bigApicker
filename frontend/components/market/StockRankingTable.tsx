"use client";

import {
  createColumnHelper,
  flexRender,
  getCoreRowModel,
  getSortedRowModel,
  useReactTable,
  type SortingState
} from "@tanstack/react-table";
import { useState } from "react";
import Link from "next/link";
import type { StockRankingItem } from "@/lib/types";
import { factorLabel, formatPercent, formatPrice } from "@/lib/format";

const columnHelper = createColumnHelper<StockRankingItem>();

const columns = [
  columnHelper.accessor("rank", { header: "#", cell: (info) => info.getValue(), size: 44 }),
  columnHelper.accessor("code", { header: "代码" }),
  columnHelper.accessor("name", {
    header: "名称",
    cell: (info) => (
      <Link className="font-medium text-ink hover:text-rise" href={`/stocks?code=${info.row.original.code}`}>
        {info.getValue()}
      </Link>
    )
  }),
  columnHelper.accessor("total_score", {
    header: "总分",
    cell: (info) => <span className="block bg-emerald-700 px-2 py-1 text-center font-semibold text-white">{info.getValue().toFixed(1)}</span>
  }),
  columnHelper.accessor("latest_price", { header: "收盘价", cell: (info) => formatPrice(info.getValue()) }),
  columnHelper.accessor("sector", { header: "板块" }),
  columnHelper.accessor("pct_change", {
    header: "涨跌幅",
    cell: (info) => <span className={info.getValue() >= 0 ? "text-rise" : "text-fall"}>{formatPercent(info.getValue())}</span>
  }),
  ...(["auction", "theme", "limit_up", "volume_price", "sector", "capital"] as const).map((key) =>
    columnHelper.accessor((row) => row.factors[key], {
      id: key,
      header: factorLabel(key),
      cell: (info) => Number(info.getValue()).toFixed(1)
    })
  )
];

export function StockRankingTable({ data, isLoading }: { data: StockRankingItem[]; isLoading: boolean }) {
  const [sorting, setSorting] = useState<SortingState>([{ id: "total_score", desc: true }]);
  const table = useReactTable({
    data,
    columns,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel()
  });

  if (isLoading) {
    return <div className="flex min-h-72 items-center justify-center bg-panel text-sm text-slate-500">加载榜单...</div>;
  }

  if (!data.length) {
    return <div className="flex min-h-72 items-center justify-center bg-panel text-sm text-slate-500">暂无符合条件的股票</div>;
  }

  return (
    <div className="overflow-auto border border-line bg-panel">
      <table className="min-w-[980px] border-collapse text-sm">
        <thead className="sticky top-0 bg-slate-50">
          {table.getHeaderGroups().map((headerGroup) => (
            <tr key={headerGroup.id}>
              {headerGroup.headers.map((header) => (
                <th
                  key={header.id}
                  className="whitespace-nowrap border-b border-r border-line px-3 py-2 text-left font-medium text-slate-500"
                  onClick={header.column.getToggleSortingHandler()}
                >
                  {flexRender(header.column.columnDef.header, header.getContext())}
                </th>
              ))}
            </tr>
          ))}
        </thead>
        <tbody>
          {table.getRowModel().rows.map((row) => (
            <tr key={row.id} className="hover:bg-red-50/40">
              {row.getVisibleCells().map((cell) => (
                <td key={cell.id} className="whitespace-nowrap border-b border-r border-line px-3 py-2">
                  {flexRender(cell.column.columnDef.cell, cell.getContext())}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
