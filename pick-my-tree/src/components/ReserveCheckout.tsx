"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import type { InventoryStatus } from "@/lib/types";

type Step = "form" | "held" | "done" | "error";

export function ReserveCheckout(props: {
  treeId: string;
  physicalId: string;
  priceInr: number;
  holdMinutes: number;
  termsVersion: string;
  cancellationPolicy: string;
  cropShortfallPolicy: string;
  fruitAllocationNote: string;
  deliveryChargeInr: number;
  status: InventoryStatus;
}) {
  const router = useRouter();
  const [step, setStep] = useState<Step>(
    props.status === "available" ? "form" : "error",
  );
  const [nickname, setNickname] = useState("");
  const [name, setName] = useState("Priya Raman");
  const [email, setEmail] = useState("priya@example.com");
  const [terms, setTerms] = useState(false);
  const [reservationId, setReservationId] = useState<string | null>(null);
  const [holdExpiresAt, setHoldExpiresAt] = useState<string | null>(null);
  const [secondsLeft, setSecondsLeft] = useState(props.holdMinutes * 60);
  const [message, setMessage] = useState(
    props.status === "available"
      ? ""
      : "This tree is not available for a new reservation.",
  );
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (step !== "held" || !holdExpiresAt) return;
    const tick = () => {
      const left = Math.max(
        0,
        Math.floor((new Date(holdExpiresAt).getTime() - Date.now()) / 1000),
      );
      setSecondsLeft(left);
      if (left === 0) {
        setStep("error");
        setMessage("Hold expired. The tree was released back to the catalog.");
      }
    };
    tick();
    const id = window.setInterval(tick, 1000);
    return () => window.clearInterval(id);
  }, [step, holdExpiresAt]);

  async function placeHold(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setMessage("");
    try {
      const res = await fetch("/api/reservations/hold", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          treeId: props.treeId,
          nickname,
          termsAccepted: terms,
          customerName: name,
          customerEmail: email,
        }),
      });
      const data = await res.json();
      if (!data.ok) {
        setStep("error");
        setMessage(data.error ?? "Could not place hold.");
        return;
      }
      setReservationId(data.reservation.id);
      setHoldExpiresAt(data.reservation.holdExpiresAt);
      setStep("held");
    } catch {
      setMessage("Network error placing hold.");
      setStep("error");
    } finally {
      setBusy(false);
    }
  }

  async function pay(succeed: boolean) {
    if (!reservationId) return;
    setBusy(true);
    setMessage("");
    try {
      const res = await fetch("/api/reservations/pay", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          reservationId,
          succeed,
          providerEventId: `demo_evt_${reservationId}_${Date.now()}`,
        }),
      });
      const data = await res.json();
      if (!data.ok) {
        setStep("error");
        setMessage(data.error ?? "Payment unsuccessful.");
        return;
      }
      setStep("done");
      setMessage(
        `Confirmed ${data.reservation.confirmationCode}. Your tree nickname is “${data.reservation.nickname}”.`,
      );
      router.refresh();
    } catch {
      setStep("error");
      setMessage("Network error during demo payment.");
    } finally {
      setBusy(false);
    }
  }

  if (step === "done") {
    return (
      <div className="mt-8 rounded-2xl border border-leaf/30 bg-leaf/10 p-6">
        <p className="font-display text-2xl text-forest-950">Reservation confirmed</p>
        <p className="mt-2 text-sm text-forest-800/80">{message}</p>
        <Link href="/my-tree" className="btn-primary mt-6 inline-flex">
          Go to My Tree
        </Link>
      </div>
    );
  }

  if (step === "error" && !reservationId) {
    return (
      <div className="mt-8 rounded-2xl border border-red-200 bg-red-50 p-6">
        <p className="font-display text-2xl text-forest-950">Cannot reserve</p>
        <p className="mt-2 text-sm text-forest-800/80">{message}</p>
        <Link href="/trees" className="btn-dark mt-6 inline-flex">
          Back to catalog
        </Link>
      </div>
    );
  }

  if (step === "held" || (step === "error" && reservationId)) {
    const mm = String(Math.floor(secondsLeft / 60)).padStart(2, "0");
    const ss = String(secondsLeft % 60).padStart(2, "0");
    return (
      <div className="mt-8 space-y-4 rounded-2xl border border-gold/30 bg-ivory-100 p-6">
        <p className="sample-badge">Demo payment — not a live charge</p>
        <h2 className="font-display text-2xl">Complete demo payment</h2>
        <p className="text-sm text-forest-800/80">
          Tree {props.physicalId} is held for you. Hold timer:{" "}
          <strong>
            {mm}:{ss}
          </strong>
        </p>
        <p className="text-lg font-semibold">
          Total: ₹{props.priceInr.toLocaleString("en-IN")}
        </p>
        {message ? (
          <p className="rounded-md bg-red-50 p-3 text-sm text-red-800">{message}</p>
        ) : null}
        <div className="flex flex-col gap-3 sm:flex-row">
          <button
            type="button"
            className="btn-primary"
            disabled={busy || secondsLeft === 0}
            onClick={() => pay(true)}
          >
            Pay with Demo (success)
          </button>
          <button
            type="button"
            className="btn-dark"
            disabled={busy || secondsLeft === 0}
            onClick={() => pay(false)}
          >
            Simulate failed payment
          </button>
        </div>
        <p className="text-xs text-forest-700">
          Failed payments release the hold. Duplicate payment events do not create
          duplicate bookings.
        </p>
      </div>
    );
  }

  return (
    <form onSubmit={placeHold} className="mt-8 space-y-5 rounded-2xl border border-forest-800/10 bg-ivory-100 p-6">
      <div className="rounded-xl bg-forest-900 p-4 text-sm text-ivory/85">
        <p className="font-semibold text-gold">Review before hold</p>
        <p className="mt-2">{props.fruitAllocationNote}</p>
        <p className="mt-2">
          Delivery (later): ₹{props.deliveryChargeInr.toLocaleString("en-IN")}
        </p>
        <p className="mt-2">Cancellation: {props.cancellationPolicy}</p>
        <p className="mt-2">Crop shortfall: {props.cropShortfallPolicy}</p>
      </div>

      <label className="block text-sm">
        <span className="mb-1 block font-semibold">Tree nickname</span>
        <input
          required
          className="w-full rounded-md border border-forest-800/15 bg-ivory px-3 py-2.5"
          value={nickname}
          onChange={(e) => setNickname(e.target.value)}
          placeholder="e.g. Golden Grove"
        />
      </label>

      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block text-sm">
          <span className="mb-1 block font-semibold">Your name (demo)</span>
          <input
            required
            className="w-full rounded-md border border-forest-800/15 bg-ivory px-3 py-2.5"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
        </label>
        <label className="block text-sm">
          <span className="mb-1 block font-semibold">Email (demo)</span>
          <input
            required
            type="email"
            className="w-full rounded-md border border-forest-800/15 bg-ivory px-3 py-2.5"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
        </label>
      </div>

      <label className="flex items-start gap-3 text-sm">
        <input
          type="checkbox"
          className="mt-1"
          checked={terms}
          onChange={(e) => setTerms(e.target.checked)}
          required
        />
        <span>
          I accept the booking terms ({props.termsVersion}). The accepted version
          is saved with my reservation.
        </span>
      </label>

      <p className="text-lg font-semibold">
        Price: ₹{props.priceInr.toLocaleString("en-IN")}
      </p>
      <p className="text-xs text-forest-700">
        Placing a hold locks this tree for {props.holdMinutes} minutes during
        checkout.
      </p>

      {message ? (
        <p className="rounded-md bg-red-50 p-3 text-sm text-red-800">{message}</p>
      ) : null}

      <button type="submit" className="btn-primary w-full sm:w-auto" disabled={busy}>
        {busy ? "Holding tree…" : "Place hold & continue"}
      </button>
    </form>
  );
}
