export type UserRole = "customer" | "staff" | "admin";

export type InventoryStatus = "available" | "held" | "reserved" | "sold_out";

export type ReservationStatus =
  | "pending"
  | "held"
  | "confirmed"
  | "failed"
  | "cancelled"
  | "refunded";

export type PaymentStatus =
  | "pending"
  | "succeeded"
  | "failed"
  | "refunded"
  | "duplicate_ignored";

export type FulfillmentMethod = "pickup" | "delivery" | "unset";

export type FulfillmentStatus =
  | "not_open"
  | "awaiting_selection"
  | "scheduled"
  | "fulfilled";

export type HarvestMilestone =
  | "flowering"
  | "fruit_set"
  | "ripening"
  | "harvest";

export interface User {
  id: string;
  email: string;
  name: string;
  role: UserRole;
  phone?: string;
}

export interface Orchard {
  id: string;
  name: string;
  location: string;
  region: string;
  description: string;
  sampleLabel: string;
}

export interface Season {
  id: string;
  name: string;
  year: number;
  startsOn: string;
  endsOn: string;
  harvestWindowStart: string;
  harvestWindowEnd: string;
  harvestWindowIsEstimate: boolean;
}

export interface Package {
  id: string;
  seasonId: string;
  name: string;
  fruitAllocationKg: number;
  fruitAllocationNote: string;
  priceInr: number;
  deliveryChargeInr: number;
  includes: string[];
  cancellationPolicy: string;
  cropShortfallPolicy: string;
  termsVersion: string;
  holdMinutes: number;
}

export interface Tree {
  id: string;
  publicId: string;
  physicalId: string;
  orchardId: string;
  variety: "Mango (Banganapalli)" | "Guava";
  nicknameHint?: string;
  photoUrl: string;
  photoIsSample: boolean;
  ageYears: number;
  notes: string;
  approvedPublicPhotoUrls: string[];
}

export interface TreeSeasonInventory {
  id: string;
  treeId: string;
  seasonId: string;
  packageId: string;
  status: InventoryStatus;
  holdExpiresAt?: string;
  heldByReservationId?: string;
  projectedYieldKg: number;
  actualYieldKg?: number;
}

export interface Reservation {
  id: string;
  treeId: string;
  seasonId: string;
  packageId: string;
  customerId: string;
  nickname: string;
  status: ReservationStatus;
  priceInr: number;
  termsVersionAccepted: string;
  termsAcceptedAt: string;
  holdExpiresAt?: string;
  paymentId?: string;
  createdAt: string;
  confirmationCode?: string;
}

export interface Payment {
  id: string;
  reservationId: string;
  provider: "demo";
  amountInr: number;
  status: PaymentStatus;
  providerEventId: string;
  createdAt: string;
  note: string;
}

export interface HarvestUpdate {
  id: string;
  treeId: string;
  seasonId: string;
  milestone: HarvestMilestone;
  title: string;
  caption: string;
  photoUrl: string;
  takenOn: string;
  published: boolean;
  isSample: boolean;
}

export interface Fulfillment {
  id: string;
  reservationId: string;
  method: FulfillmentMethod;
  status: FulfillmentStatus;
  addressNote?: string;
  scheduledFor?: string;
}

export interface PublicTreeView {
  publicId: string;
  physicalId: string;
  variety: Tree["variety"];
  orchardName: string;
  orchardLocation: string;
  approvedPublicPhotoUrls: string[];
  currentSeasonName?: string;
  availabilityLabel: string;
  sampleLabel: string;
}

export interface BookingResult {
  ok: boolean;
  reservation?: Reservation;
  error?: string;
  code?:
    | "TREE_UNAVAILABLE"
    | "HOLD_EXPIRED"
    | "DUPLICATE_PAYMENT"
    | "ALREADY_RESERVED"
    | "PAYMENT_FAILED"
    | "INVALID_INPUT";
}
