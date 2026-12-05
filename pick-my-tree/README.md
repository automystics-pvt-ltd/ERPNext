# Pick My Tree — Phase 1 MVP

Mobile-first website for reserving a specific fruit tree at a Tamil Nadu orchard, following its season, and receiving the harvest benefit.

## Stack

- Next.js (App Router) + TypeScript + Tailwind CSS
- In-memory demo store (PostgreSQL / Auth.js / Razorpay land in Phase 2)
- Cinematic hero video at `public/videos/hero-orchard.mp4` (Ken Burns film from the brand banner; Higgsfield AI generation pending credits)

## Quick start

```bash
cd pick-my-tree
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

```bash
npm run verify:booking   # booking invariant smoke test
npm run build            # production build
```

Copy `.env.example` to `.env.local` when you move to Phase 2.

## Routes

| Route | Description |
|---|---|
| `/` | Home with cinematic hero, available trees, how it works, package, FAQ teaser |
| `/trees` | Catalog with variety + availability filters |
| `/trees/[treeId]` | Tree detail, policies, **Reserve this tree** |
| `/reserve/[treeId]` | Demo hold + demo payment checkout |
| `/my-tree` | Customer dashboard, nickname, timeline, fulfillment stub |
| `/t/[treePublicId]` | Public QR page (approved tree data only) |
| `/admin` | Farm admin stub + QR links |
| `/admin/print-qr/[treePublicId]` | Printable QR tag |
| `/faq` | FAQ |
| `/contact` | Contact |
| `/auth` | Demo sign-up / sign-in / recovery |

## Sample data

All seed orchard, tree, package, harvest, and contact records are labeled **Sample data**. Launch orchard: **Kodaikanal Ridge Orchard**. Varieties: **Mango (Banganapalli)** and **Guava**.

## What runs for real in Phase 1

- UI, routing, filters, loading/empty/sold-out states
- In-memory hold + confirm booking path
- One confirmed reservation per tree per season
- Failed demo payment releases the hold
- Duplicate payment events do not create duplicate bookings
- Public QR page omits customer PII and booking details

## Still mocked / remaining

- PostgreSQL schema & migrations
- Auth.js (current auth is demo in-memory session)
- Razorpay test webhooks (use labeled Demo payment)
- Farm admin CRUD, uploads, harvest publishing
- Fulfillment selection, shortage/refund workflows, notifications

## Production payment integration (Phase 2)

1. Create a Razorpay test account and set `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`.
2. Create orders server-side; never expose the secret to the browser.
3. Confirm bookings only inside the webhook / verified payment handler, in the same DB transaction that enforces uniqueness on `(tree_id, season_id)` for confirmed rows.
4. On late payment after hold expiry, log and trigger refund/support per policy.

## Design

Deep forest green, warm ivory (`#FFFDF5`), muted gold (`#D4AF37`). Brand banner: `public/brand/pick-my-tree-banner.jpg`.
