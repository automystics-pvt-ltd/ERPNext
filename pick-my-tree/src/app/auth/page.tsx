"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

export default function AuthPage() {
  const router = useRouter();
  const [mode, setMode] = useState<"signin" | "signup" | "recover">("signin");
  const [name, setName] = useState("Priya Raman");
  const [email, setEmail] = useState("priya@example.com");
  const [password, setPassword] = useState("demo-password");
  const [message, setMessage] = useState("");

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch("/api/auth/demo", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: mode, name, email, password }),
    });
    const data = await res.json();
    setMessage(data.message ?? (data.ok ? "Done" : "Failed"));
    if (data.ok) {
      router.refresh();
      router.push("/my-tree");
    }
  }

  return (
    <div className="bg-ivory pb-16 pt-10">
      <div className="section-shell max-w-md">
        <p className="sample-badge mb-4">Demo auth · no real passwords stored</p>
        <h1 className="font-display text-4xl text-forest-950">
          {mode === "signin"
            ? "Sign in"
            : mode === "signup"
              ? "Create account"
              : "Password recovery"}
        </h1>
        <p className="mt-2 text-sm text-forest-800/75">
          Phase 1 uses a demo session cookie-less in-memory session. Phase 2
          connects Auth.js + PostgreSQL.
        </p>

        <div className="mt-6 flex gap-2 text-sm">
          {(["signin", "signup", "recover"] as const).map((m) => (
            <button
              key={m}
              type="button"
              className={`rounded-md px-3 py-2 ${
                mode === m ? "bg-forest-800 text-ivory" : "bg-ivory-200 text-forest-800"
              }`}
              onClick={() => setMode(m)}
            >
              {m === "signin" ? "Sign in" : m === "signup" ? "Sign up" : "Recover"}
            </button>
          ))}
        </div>

        <form onSubmit={submit} className="mt-6 space-y-4 rounded-2xl border border-forest-800/10 bg-ivory-100 p-6">
          {mode === "signup" ? (
            <label className="block text-sm">
              <span className="mb-1 block font-semibold">Name</span>
              <input
                className="w-full rounded-md border border-forest-800/15 bg-ivory px-3 py-2.5"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
              />
            </label>
          ) : null}
          <label className="block text-sm">
            <span className="mb-1 block font-semibold">Email</span>
            <input
              type="email"
              required
              className="w-full rounded-md border border-forest-800/15 bg-ivory px-3 py-2.5"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </label>
          {mode !== "recover" ? (
            <label className="block text-sm">
              <span className="mb-1 block font-semibold">Password</span>
              <input
                type="password"
                required
                className="w-full rounded-md border border-forest-800/15 bg-ivory px-3 py-2.5"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </label>
          ) : null}
          <button type="submit" className="btn-primary w-full">
            {mode === "recover" ? "Send recovery link (demo)" : "Continue"}
          </button>
          {message ? <p className="text-sm text-forest-800">{message}</p> : null}
        </form>
        <Link href="/my-tree" className="mt-6 inline-block text-sm text-gold-deep hover:underline">
          Skip to My Tree →
        </Link>
      </div>
    </div>
  );
}
