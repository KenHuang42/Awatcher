"use client";

import { useState, type FormEvent } from "react";

interface SearchBarProps {
  onSearch: (symbol: string) => void;
  loading: boolean;
}

export function SearchBar({ onSearch, loading }: SearchBarProps) {
  const [value, setValue] = useState("");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = value.trim();
    if (trimmed) onSearch(trimmed);
  };

  return (
    <form onSubmit={handleSubmit} className="flex gap-3">
      <input
        type="text"
        value={value}
        onChange={(e) => setValue(e.target.value)}
        placeholder="输入代码，如 510300 / 600519 / 000001"
        className="flex-1 rounded border border-[#30363d] bg-[#0d1117] px-4 py-2.5 text-sm text-[#c9d1d9] placeholder-[#6e7681] outline-none focus:border-[#58a6ff] transition-colors"
        disabled={loading}
      />
      <button
        type="submit"
        disabled={loading || !value.trim()}
        className="rounded bg-[#1f6feb] px-5 py-2.5 text-sm font-medium text-white hover:bg-[#388bfd] disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
      >
        {loading ? "查询中..." : "查询"}
      </button>
    </form>
  );
}
