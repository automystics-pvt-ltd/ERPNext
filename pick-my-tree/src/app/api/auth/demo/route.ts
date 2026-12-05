import { NextResponse } from "next/server";
import { setDemoSession } from "@/lib/store";

export async function POST(request: Request) {
  const body = await request.json().catch(() => null);
  if (!body || typeof body !== "object") {
    return NextResponse.json({ ok: false, message: "Invalid body" }, { status: 400 });
  }

  const action = String(body.action ?? "signin");
  const email = String(body.email ?? "").trim();
  const name = String(body.name ?? "Guest").trim();

  if (!email) {
    return NextResponse.json({ ok: false, message: "Email required" }, { status: 400 });
  }

  if (action === "recover") {
    return NextResponse.json({
      ok: true,
      message:
        "Demo recovery: pretend email sent. No password store in Phase 1.",
    });
  }

  setDemoSession({ email, name: name || email.split("@")[0] });
  return NextResponse.json({
    ok: true,
    message:
      action === "signup"
        ? "Demo account created and signed in."
        : "Demo signed in.",
  });
}
