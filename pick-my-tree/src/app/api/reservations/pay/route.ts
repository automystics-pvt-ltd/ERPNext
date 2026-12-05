import { NextResponse } from "next/server";
import { confirmDemoPayment } from "@/lib/store";

export async function POST(request: Request) {
  const body = await request.json().catch(() => null);
  if (!body || typeof body !== "object") {
    return NextResponse.json(
      { ok: false, error: "Invalid JSON body." },
      { status: 400 },
    );
  }

  const reservationId = String(body.reservationId ?? "");
  const providerEventId = String(
    body.providerEventId ?? `demo_evt_${reservationId}_${Date.now()}`,
  );
  const succeed = body.succeed !== false;

  const result = confirmDemoPayment({
    reservationId,
    providerEventId,
    succeed,
  });

  return NextResponse.json(result, {
    status: result.ok ? 200 : result.code === "DUPLICATE_PAYMENT" ? 200 : 409,
  });
}
