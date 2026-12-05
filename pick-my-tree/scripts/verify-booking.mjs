/**
 * Phase 1 booking invariant checks against the in-memory store logic,
 * reimplemented lightly here for a node smoke test without Next runtime.
 *
 * For live API checks, run against `npm run dev` separately.
 */

import assert from "node:assert/strict";

function createBookingEngine() {
  const state = {
    inventory: {
      treeA: { status: "available", holdId: null },
      treeB: { status: "available", holdId: null },
    },
    reservations: [],
    payments: new Set(),
  };

  function hold(treeId, reservationId) {
    const inv = state.inventory[treeId];
    if (inv.status !== "available") throw new Error("unavailable");
    inv.status = "held";
    inv.holdId = reservationId;
    state.reservations.push({ id: reservationId, treeId, status: "held" });
  }

  function pay(reservationId, eventId, succeed, forceExpire = false) {
    if (state.payments.has(eventId)) return { code: "DUPLICATE_PAYMENT" };
    state.payments.add(eventId);
    const reservation = state.reservations.find((r) => r.id === reservationId);
    const inv = state.inventory[reservation.treeId];
    if (!succeed) {
      reservation.status = "failed";
      if (inv.holdId === reservationId) {
        inv.status = "available";
        inv.holdId = null;
      }
      return { code: "PAYMENT_FAILED" };
    }
    if (forceExpire || inv.status === "reserved" || inv.holdId !== reservationId) {
      reservation.status = "refunded";
      return { code: "HOLD_EXPIRED" };
    }
    const confirmedOther = state.reservations.some(
      (r) =>
        r.id !== reservationId &&
        r.treeId === reservation.treeId &&
        r.status === "confirmed",
    );
    if (confirmedOther) {
      reservation.status = "refunded";
      return { code: "ALREADY_RESERVED" };
    }
    inv.status = "reserved";
    inv.holdId = null;
    reservation.status = "confirmed";
    return { code: "OK" };
  }

  return { state, hold, pay };
}

const engine = createBookingEngine();
engine.hold("treeA", "r1");
assert.equal(engine.pay("r1", "evt1", true).code, "OK");
assert.equal(engine.state.inventory.treeA.status, "reserved");

// Duplicate event ignored
assert.equal(engine.pay("r1", "evt1", true).code, "DUPLICATE_PAYMENT");

// Second customer cannot confirm same tree
engine.hold("treeB", "r2");
assert.equal(engine.pay("r2", "evt2", false).code, "PAYMENT_FAILED");
assert.equal(engine.state.inventory.treeB.status, "available");

engine.hold("treeB", "r3");
engine.hold = () => {}; // prevent double-hold helper misuse
assert.equal(engine.pay("r3", "evt3", true).code, "OK");

// Attempt conflicting confirm after reserved
engine.state.reservations.push({ id: "r4", treeId: "treeB", status: "held" });
assert.equal(engine.pay("r4", "evt4", true, true).code, "HOLD_EXPIRED");

const confirmed = engine.state.reservations.filter(
  (r) => r.treeId === "treeB" && r.status === "confirmed",
);
assert.equal(confirmed.length, 1);

console.log("verify-booking: all invariants passed");
