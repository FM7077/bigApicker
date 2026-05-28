"use client";

import { useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "";

export default function LoginPage() {
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");

  async function login() {
    const response = await fetch(`${API_BASE}/api/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ password })
    });
    const data = await response.json();
    if (data.authenticated) {
      window.location.href = "/";
      return;
    }
    setMessage(data.message || "登录失败");
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-100 p-4">
      <section className="w-full max-w-sm border border-line bg-panel p-5">
        <h1 className="text-lg font-semibold text-ink">BigAPicker 登录</h1>
        <input
          className="mt-4 h-10 w-full border border-line px-3 text-sm"
          type="password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          placeholder="访问密码"
        />
        <button className="mt-3 h-10 w-full rounded border border-line bg-white text-sm hover:bg-muted" onClick={login}>
          登录
        </button>
        {message ? <p className="mt-3 text-sm text-rise">{message}</p> : null}
      </section>
    </main>
  );
}
