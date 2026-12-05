import type {
  Fulfillment,
  HarvestUpdate,
  Orchard,
  Package,
  Payment,
  Reservation,
  Season,
  Tree,
  TreeSeasonInventory,
  User,
} from "./types";

export const SAMPLE_LABEL = "Sample data";

export const orchard: Orchard = {
  id: "orch-kodaikanal-1",
  name: "Kodaikanal Ridge Orchard",
  location: "Kodaikanal, Dindigul District, Tamil Nadu",
  region: "Tamil Nadu, India",
  description:
    "A single launch orchard nestled on a misty ridge. Every tree is tagged, photographed, and reserved by one customer per season.",
  sampleLabel: SAMPLE_LABEL,
};

export const season: Season = {
  id: "season-2026",
  name: "Season 2026",
  year: 2026,
  startsOn: "2026-01-15",
  endsOn: "2026-07-31",
  harvestWindowStart: "2026-05-20",
  harvestWindowEnd: "2026-06-30",
  harvestWindowIsEstimate: true,
};

export const seasonalPackage: Package = {
  id: "pkg-2026-standard",
  seasonId: season.id,
  name: "Seasonal Tree Package",
  fruitAllocationKg: 15,
  fruitAllocationNote:
    "About 15 kg of fruit from your reserved tree across the harvest window, subject to natural yield.",
  priceInr: 8999,
  deliveryChargeInr: 499,
  includes: [
    "Exclusive reservation of one physical tree for Season 2026",
    "Nickname your tree and follow dated farm photo updates",
    "Seasonal fruit allocation from your tree",
    "Pickup at the orchard or delivery within Tamil Nadu (delivery charge applies)",
  ],
  cancellationPolicy:
    "Cancellations before harvest opens receive a full refund of the package price. After fulfillment selection opens, cancellations are handled as store credit for the next season unless required by law.",
  cropShortfallPolicy:
    "If actual yield falls more than 30% below the projected allocation, we offer a substitution from orchard surplus, a partial credit, or a refund under the shortage policy recorded on your booking.",
  termsVersion: "terms-v1.0-2026-03",
  holdMinutes: 10,
};

export const users: User[] = [
  {
    id: "user-demo-customer",
    email: "priya@example.com",
    name: "Priya Raman",
    role: "customer",
    phone: "+91 90000 00001",
  },
  {
    id: "user-demo-staff",
    email: "farm@pickmytree.example",
    name: "Arun Farm Staff",
    role: "staff",
  },
  {
    id: "user-demo-admin",
    email: "owner@pickmytree.example",
    name: "Meena Orchard Owner",
    role: "admin",
  },
];

const treeDefs: Array<{
  physicalId: string;
  publicId: string;
  variety: Tree["variety"];
  ageYears: number;
  notes: string;
}> = [
  {
    physicalId: "PMT-M-001",
    publicId: "kdr-m001",
    variety: "Mango (Banganapalli)",
    ageYears: 12,
    notes: "South slope, morning sun. Strong flowering history.",
  },
  {
    physicalId: "PMT-M-002",
    publicId: "kdr-m002",
    variety: "Mango (Banganapalli)",
    ageYears: 9,
    notes: "Near stone path. Easy farm-visit access.",
  },
  {
    physicalId: "PMT-M-003",
    publicId: "kdr-m003",
    variety: "Mango (Banganapalli)",
    ageYears: 15,
    notes: "Mature canopy with reliable mid-season fruit.",
  },
  {
    physicalId: "PMT-M-004",
    publicId: "kdr-m004",
    variety: "Mango (Banganapalli)",
    ageYears: 8,
    notes: "Younger tree with vigorous growth this season.",
  },
  {
    physicalId: "PMT-M-005",
    publicId: "kdr-m005",
    variety: "Mango (Banganapalli)",
    ageYears: 11,
    notes: "West windbreak row. Dense leaf cover.",
  },
  {
    physicalId: "PMT-G-001",
    publicId: "kdr-g001",
    variety: "Guava",
    ageYears: 7,
    notes: "Terrace block A. Fragrant white blossoms.",
  },
  {
    physicalId: "PMT-G-002",
    publicId: "kdr-g002",
    variety: "Guava",
    ageYears: 6,
    notes: "Terrace block B. Compact and productive.",
  },
  {
    physicalId: "PMT-G-003",
    publicId: "kdr-g003",
    variety: "Guava",
    ageYears: 10,
    notes: "Ridge edge with evening light.",
  },
  {
    physicalId: "PMT-G-004",
    publicId: "kdr-g004",
    variety: "Guava",
    ageYears: 5,
    notes: "Newest planting. First full commercial season.",
  },
  {
    physicalId: "PMT-M-006",
    publicId: "kdr-m006",
    variety: "Mango (Banganapalli)",
    ageYears: 14,
    notes: "Heritage tree near the farm gate.",
  },
];

export const trees: Tree[] = treeDefs.map((t, index) => ({
  id: `tree-${t.physicalId.toLowerCase()}`,
  publicId: t.publicId,
  physicalId: t.physicalId,
  orchardId: orchard.id,
  variety: t.variety,
  photoUrl: `/brand/pick-my-tree-banner.jpg`,
  photoIsSample: true,
  ageYears: t.ageYears,
  notes: t.notes,
  approvedPublicPhotoUrls: ["/brand/pick-my-tree-banner.jpg"],
  nicknameHint: index === 0 ? "Golden Grove" : undefined,
}));

/** Initial inventory: mix of available, held, reserved */
export function buildInitialInventory(): TreeSeasonInventory[] {
  const holdExpiry = new Date(Date.now() + 8 * 60 * 1000).toISOString();
  return trees.map((tree, index) => {
    let status: TreeSeasonInventory["status"] = "available";
    let holdExpiresAt: string | undefined;
    let heldByReservationId: string | undefined;

    if (index === 0) {
      status = "reserved";
    } else if (index === 1) {
      status = "held";
      holdExpiresAt = holdExpiry;
      heldByReservationId = "res-hold-demo";
    } else if (index === trees.length - 1) {
      status = "sold_out";
    }

    return {
      id: `inv-${tree.id}-${season.id}`,
      treeId: tree.id,
      seasonId: season.id,
      packageId: seasonalPackage.id,
      status,
      holdExpiresAt,
      heldByReservationId,
      projectedYieldKg: tree.variety.startsWith("Mango") ? 18 : 12,
      actualYieldKg: undefined,
    };
  });
}

export const initialReservations: Reservation[] = [
  {
    id: "res-confirmed-demo",
    treeId: trees[0].id,
    seasonId: season.id,
    packageId: seasonalPackage.id,
    customerId: users[0].id,
    nickname: "Golden Grove",
    status: "confirmed",
    priceInr: seasonalPackage.priceInr,
    termsVersionAccepted: seasonalPackage.termsVersion,
    termsAcceptedAt: "2026-02-01T10:00:00.000Z",
    paymentId: "pay-demo-1",
    createdAt: "2026-02-01T09:50:00.000Z",
    confirmationCode: "PMT-2026-GOLD",
  },
  {
    id: "res-hold-demo",
    treeId: trees[1].id,
    seasonId: season.id,
    packageId: seasonalPackage.id,
    customerId: "user-guest-hold",
    nickname: "Pending Hold",
    status: "held",
    priceInr: seasonalPackage.priceInr,
    termsVersionAccepted: seasonalPackage.termsVersion,
    termsAcceptedAt: new Date().toISOString(),
    holdExpiresAt: new Date(Date.now() + 8 * 60 * 1000).toISOString(),
    createdAt: new Date().toISOString(),
  },
];

export const initialPayments: Payment[] = [
  {
    id: "pay-demo-1",
    reservationId: "res-confirmed-demo",
    provider: "demo",
    amountInr: seasonalPackage.priceInr,
    status: "succeeded",
    providerEventId: "demo_evt_confirmed_1",
    createdAt: "2026-02-01T09:55:00.000Z",
    note: "Demo payment — Sample data",
  },
];

export const initialHarvestUpdates: HarvestUpdate[] = [
  {
    id: "hu-1",
    treeId: trees[0].id,
    seasonId: season.id,
    milestone: "flowering",
    title: "Flowering begins",
    caption: "First pale blossoms on the south canopy. Sample data.",
    photoUrl: "/brand/pick-my-tree-banner.jpg",
    takenOn: "2026-02-18",
    published: true,
    isSample: true,
  },
  {
    id: "hu-2",
    treeId: trees[0].id,
    seasonId: season.id,
    milestone: "fruit_set",
    title: "Fruit set",
    caption: "Small green fruit forming after flowering. Sample data.",
    photoUrl: "/brand/pick-my-tree-banner.jpg",
    takenOn: "2026-03-22",
    published: true,
    isSample: true,
  },
];

export const initialFulfillments: Fulfillment[] = [
  {
    id: "ful-1",
    reservationId: "res-confirmed-demo",
    method: "unset",
    status: "not_open",
  },
];

export const faqItems = [
  {
    q: "What am I reserving?",
    a: "You reserve one specific physical tree for a season. You receive the harvest benefit defined in the seasonal package, plus dated farm photo updates.",
  },
  {
    q: "Can two people reserve the same tree?",
    a: "No. Each tree accepts a maximum of one confirmed customer reservation per season.",
  },
  {
    q: "How do pickup and delivery work?",
    a: "When fulfillment opens near harvest, you choose orchard pickup or delivery within Tamil Nadu. Delivery adds the published delivery charge.",
  },
  {
    q: "What if the crop is short?",
    a: "Projected harvest dates are estimates. If yield falls short under the published policy, we offer substitution, credit, or refund as configured for your booking.",
  },
  {
    q: "Is this live payment?",
    a: "Phase 1 uses a clearly labeled Demo payment flow. Production will use an Indian payment provider with server-side verification.",
  },
];
