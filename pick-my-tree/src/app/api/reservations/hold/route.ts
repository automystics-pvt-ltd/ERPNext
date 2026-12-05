import { NextResponse } from "next/server";
import { placeHold } from "@/lib/store";

export async function POST(request: Request) {
  const body = await request.json().catch(() => null);
  if (!body || typeof body !== "object") {
    return NextResponse.json(
      { ok: false, error: "Invalid JSON body." },
      { status: 400 },
    );
  }

  const result = placeHold({
    treeId: String(body.treeId ?? ""),
    nickname: String(body.nickname ?? ""),
    termsAccepted: Boolean(body.termsAccepted),
    customerName: body.customerName ? String(body.customerName) : undefined,
    customerEmail: body.customerEmail ? String(body.customerEmail) : undefined,
  });

  return NextResponse.json(result, { status: result.ok ? 200 : 409 });
}
