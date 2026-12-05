import {
  buildInitialInventory,
  initialFulfillments,
  initialHarvestUpdates,
  initialPayments,
  initialReservations,
  orchard,
  season,
  seasonalPackage,
  trees,
  users,
} from "./seed";
import type {
  BookingResult,
  Fulfillment,
  HarvestUpdate,
  Payment,
  PublicTreeView,
  Reservation,
  Tree,
  TreeSeasonInventory,
} from "./types";

type DemoSession = {
  userId: string;
  email: string;
  name: string;
} | null;

type StoreState = {
  inventory: TreeSeasonInventory[];
  reservations: Reservation[];
  payments: Payment[];
  harvestUpdates: HarvestUpdate[];
  fulfillments: Fulfillment[];
  session: DemoSession;
  processedPaymentEvents: Set<string>;
};

declare global {
  // eslint-disable-next-line no-var
  var __pickMyTreeStore: StoreState | undefined;
}

function createState(): StoreState {
  return {
    inventory: buildInitialInventory(),
    reservations: [...initialReservations],
    payments: [...initialPayments],
    harvestUpdates: [...initialHarvestUpdates],
    fulfillments: [...initialFulfillments],
    session: {
      userId: users[0].id,
      email: users[0].email,
      name: users[0].name,
    },
    processedPaymentEvents: new Set(["demo_evt_confirmed_1"]),
  };
}

function getStore(): StoreState {
  if (!globalThis.__pickMyTreeStore) {
    globalThis.__pickMyTreeStore = createState();
  }
  return globalThis.__pickMyTreeStore;
}

export function resetDemoStore() {
  globalThis.__pickMyTreeStore = createState();
}

function now() {
  return new Date();
}

function addMinutes(date: Date, minutes: number) {
  return new Date(date.getTime() + minutes * 60_000);
}

/** Release expired holds before reads/writes */
export function sweepExpiredHolds(at: Date = now()) {
  const store = getStore();
  for (const inv of store.inventory) {
    if (
      inv.status === "held" &&
      inv.holdExpiresAt &&
      new Date(inv.holdExpiresAt).getTime() <= at.getTime()
    ) {
      const reservation = store.reservations.find(
        (r) => r.id === inv.heldByReservationId,
      );
      if (reservation && reservation.status === "held") {
        reservation.status = "failed";
        reservation.holdExpiresAt = undefined;
      }
      inv.status = "available";
      inv.holdExpiresAt = undefined;
      inv.heldByReservationId = undefined;
    }
  }
}

export function getCatalog() {
  sweepExpiredHolds();
  const store = getStore();
  return trees.map((tree) => {
    const inventory = store.inventory.find(
      (i) => i.treeId === tree.id && i.seasonId === season.id,
    )!;
    return {
      tree,
      inventory,
      orchard,
      season,
      package: seasonalPackage,
    };
  });
}

export function getTreeDetail(treeId: string) {
  sweepExpiredHolds();
  const tree = trees.find((t) => t.id === treeId || t.physicalId === treeId);
  if (!tree) return null;
  const store = getStore();
  const inventory = store.inventory.find(
    (i) => i.treeId === tree.id && i.seasonId === season.id,
  )!;
  return {
    tree,
    inventory,
    orchard,
    season,
    package: seasonalPackage,
  };
}

export function getPublicTree(publicId: string): PublicTreeView | null {
  sweepExpiredHolds();
  const tree = trees.find((t) => t.publicId === publicId);
  if (!tree) return null;
  const store = getStore();
  const inventory = store.inventory.find(
    (i) => i.treeId === tree.id && i.seasonId === season.id,
  );
  const availabilityLabel =
    inventory?.status === "available"
      ? "Available this season"
      : inventory?.status === "held"
        ? "Temporarily held"
        : inventory?.status === "reserved"
          ? "Reserved for this season"
          : "Not available";

  return {
    publicId: tree.publicId,
    physicalId: tree.physicalId,
    variety: tree.variety,
    orchardName: orchard.name,
    orchardLocation: orchard.location,
    approvedPublicPhotoUrls: tree.approvedPublicPhotoUrls,
    currentSeasonName: season.name,
    availabilityLabel,
    sampleLabel: orchard.sampleLabel,
  };
}

export function getSession() {
  return getStore().session;
}

export function setDemoSession(input: {
  email: string;
  name: string;
} | null) {
  const store = getStore();
  if (!input) {
    store.session = null;
    return null;
  }
  store.session = {
    userId: `user-demo-${input.email}`,
    email: input.email,
    name: input.name,
  };
  return store.session;
}

export function getMyReservations() {
  sweepExpiredHolds();
  const store = getStore();
  const session = store.session;
  if (!session) return [];
  return store.reservations
    .filter(
      (r) =>
        r.customerId === session.userId ||
        (session.userId === users[0].id && r.customerId === users[0].id),
    )
    .map((reservation) => {
      const tree = trees.find((t) => t.id === reservation.treeId)!;
      const harvestUpdates = store.harvestUpdates
        .filter(
          (h) =>
            h.treeId === tree.id &&
            h.seasonId === reservation.seasonId &&
            h.published,
        )
        .sort((a, b) => a.takenOn.localeCompare(b.takenOn));
      const fulfillment = store.fulfillments.find(
        (f) => f.reservationId === reservation.id,
      );
      const payment = store.payments.find((p) => p.id === reservation.paymentId);
      return {
        reservation,
        tree,
        orchard,
        season,
        package: seasonalPackage,
        harvestUpdates,
        fulfillment,
        payment,
      };
    });
}

function createId(prefix: string) {
  return `${prefix}-${Math.random().toString(36).slice(2, 10)}`;
}

export function placeHold(input: {
  treeId: string;
  nickname: string;
  termsAccepted: boolean;
  customerName?: string;
  customerEmail?: string;
}): BookingResult {
  sweepExpiredHolds();
  const store = getStore();

  if (!input.nickname.trim() || !input.termsAccepted) {
    return { ok: false, code: "INVALID_INPUT", error: "Nickname and terms acceptance are required." };
  }

  const detail = getTreeDetail(input.treeId);
  if (!detail) {
    return { ok: false, code: "INVALID_INPUT", error: "Tree not found." };
  }

  const inv = store.inventory.find(
    (i) => i.treeId === detail.tree.id && i.seasonId === season.id,
  )!;

  if (inv.status === "reserved" || inv.status === "sold_out") {
    return {
      ok: false,
      code: "ALREADY_RESERVED",
      error: "This tree already has a confirmed reservation for the season.",
    };
  }

  if (inv.status === "held") {
    return {
      ok: false,
      code: "TREE_UNAVAILABLE",
      error: "This tree is temporarily held by another checkout.",
    };
  }

  let session = store.session;
  if (!session && input.customerEmail && input.customerName) {
    session = setDemoSession({
      email: input.customerEmail,
      name: input.customerName,
    });
  }
  if (!session) {
    return {
      ok: false,
      code: "INVALID_INPUT",
      error: "Sign in or provide guest details to continue (demo).",
    };
  }

  const holdExpiresAt = addMinutes(
    now(),
    seasonalPackage.holdMinutes,
  ).toISOString();
  const reservation: Reservation = {
    id: createId("res"),
    treeId: detail.tree.id,
    seasonId: season.id,
    packageId: seasonalPackage.id,
    customerId: session.userId,
    nickname: input.nickname.trim(),
    status: "held",
    priceInr: seasonalPackage.priceInr,
    termsVersionAccepted: seasonalPackage.termsVersion,
    termsAcceptedAt: now().toISOString(),
    holdExpiresAt,
    createdAt: now().toISOString(),
  };

  inv.status = "held";
  inv.holdExpiresAt = holdExpiresAt;
  inv.heldByReservationId = reservation.id;
  store.reservations.push(reservation);

  return { ok: true, reservation };
}

/**
 * Confirm payment in a single transactional path:
 * - Idempotent on providerEventId
 * - Enforces one confirmed booking per tree+season
 * - Late payment after hold expiry triggers refund flow note
 */
export function confirmDemoPayment(input: {
  reservationId: string;
  providerEventId: string;
  succeed: boolean;
}): BookingResult {
  sweepExpiredHolds();
  const store = getStore();

  if (store.processedPaymentEvents.has(input.providerEventId)) {
    const existingPayment = store.payments.find(
      (p) => p.providerEventId === input.providerEventId,
    );
    const reservation = store.reservations.find(
      (r) => r.id === existingPayment?.reservationId,
    );
    return {
      ok: Boolean(reservation && reservation.status === "confirmed"),
      reservation,
      code: "DUPLICATE_PAYMENT",
      error: "Duplicate payment event ignored — booking already processed.",
    };
  }

  const reservation = store.reservations.find(
    (r) => r.id === input.reservationId,
  );
  if (!reservation) {
    return { ok: false, code: "INVALID_INPUT", error: "Reservation not found." };
  }

  const inv = store.inventory.find(
    (i) =>
      i.treeId === reservation.treeId && i.seasonId === reservation.seasonId,
  )!;

  const paymentId = createId("pay");
  const basePayment: Payment = {
    id: paymentId,
    reservationId: reservation.id,
    provider: "demo",
    amountInr: reservation.priceInr,
    status: "pending",
    providerEventId: input.providerEventId,
    createdAt: now().toISOString(),
    note: "Demo payment — Sample data",
  };

  if (!input.succeed) {
    basePayment.status = "failed";
    store.payments.push(basePayment);
    store.processedPaymentEvents.add(input.providerEventId);
    reservation.status = "failed";
    reservation.paymentId = paymentId;
    if (inv.heldByReservationId === reservation.id) {
      inv.status = "available";
      inv.holdExpiresAt = undefined;
      inv.heldByReservationId = undefined;
    }
    return {
      ok: false,
      reservation,
      code: "PAYMENT_FAILED",
      error: "Demo payment failed. Hold released.",
    };
  }

  // Payment succeeded — check hold / availability transactionally
  const holdExpired =
    reservation.holdExpiresAt &&
    new Date(reservation.holdExpiresAt).getTime() < now().getTime();

  const alreadyConfirmedOther = store.reservations.some(
    (r) =>
      r.id !== reservation.id &&
      r.treeId === reservation.treeId &&
      r.seasonId === reservation.seasonId &&
      r.status === "confirmed",
  );

  if (
    alreadyConfirmedOther ||
    inv.status === "reserved" ||
    (holdExpired && inv.status !== "held") ||
    (inv.status === "held" && inv.heldByReservationId !== reservation.id)
  ) {
    basePayment.status = "refunded";
    basePayment.note =
      "Demo payment arrived after hold expired or tree unavailable — refund/support flow initiated (Sample data).";
    store.payments.push(basePayment);
    store.processedPaymentEvents.add(input.providerEventId);
    reservation.status = "refunded";
    reservation.paymentId = paymentId;
    console.info(
      "[booking] late-or-conflict payment refunded",
      input.providerEventId,
      reservation.id,
    );
    return {
      ok: false,
      reservation,
      code: "HOLD_EXPIRED",
      error:
        "Payment received but the tree is no longer available. Demo refund initiated.",
    };
  }

  // Atomic confirm
  inv.status = "reserved";
  inv.holdExpiresAt = undefined;
  inv.heldByReservationId = undefined;
  reservation.status = "confirmed";
  reservation.holdExpiresAt = undefined;
  reservation.paymentId = paymentId;
  reservation.confirmationCode = `PMT-${season.year}-${reservation.nickname
    .slice(0, 4)
    .toUpperCase()
    .replace(/\s/g, "")}-${reservation.id.slice(-4).toUpperCase()}`;
  basePayment.status = "succeeded";
  store.payments.push(basePayment);
  store.processedPaymentEvents.add(input.providerEventId);
  store.fulfillments.push({
    id: createId("ful"),
    reservationId: reservation.id,
    method: "unset",
    status: "not_open",
  });

  return { ok: true, reservation };
}

export function releaseHold(reservationId: string) {
  sweepExpiredHolds();
  const store = getStore();
  const reservation = store.reservations.find((r) => r.id === reservationId);
  if (!reservation || reservation.status !== "held") return;
  const inv = store.inventory.find(
    (i) =>
      i.treeId === reservation.treeId && i.seasonId === reservation.seasonId,
  );
  reservation.status = "cancelled";
  if (inv && inv.heldByReservationId === reservationId) {
    inv.status = "available";
    inv.holdExpiresAt = undefined;
    inv.heldByReservationId = undefined;
  }
}

export function assertOneConfirmedPerTreeSeason(): boolean {
  const store = getStore();
  const keys = new Map<string, number>();
  for (const r of store.reservations) {
    if (r.status !== "confirmed") continue;
    const key = `${r.treeId}::${r.seasonId}`;
    keys.set(key, (keys.get(key) ?? 0) + 1);
  }
  return [...keys.values()].every((n) => n <= 1);
}

export function getTreeById(treeId: string): Tree | undefined {
  return trees.find((t) => t.id === treeId);
}

export { orchard, season, seasonalPackage, trees, users };
