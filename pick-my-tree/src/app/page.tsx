import Image from "next/image";
import Link from "next/link";
import { CinematicHero } from "@/components/CinematicHero";
import { SampleBadge } from "@/components/SampleBadge";
import { TreeCard } from "@/components/TreeCard";
import { faqItems, seasonalPackage } from "@/lib/seed";
import { getCatalog } from "@/lib/store";

export const dynamic = "force-dynamic";

export default function HomePage() {
  const available = getCatalog()
    .filter((item) => item.inventory.status === "available")
    .slice(0, 3);

  return (
    <>
      <CinematicHero />

      <section className="bg-ivory py-16 sm:py-20">
        <div className="section-shell">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-gold-deep">
                Available now
              </p>
              <h2 className="mt-2 font-display text-3xl text-forest-950 sm:text-4xl">
                Trees ready to reserve
              </h2>
            </div>
            <Link href="/trees" className="btn-dark !py-2.5 text-xs">
              View all trees
            </Link>
          </div>
          <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {available.map((item) => (
              <TreeCard key={item.tree.id} {...item} />
            ))}
          </div>
        </div>
      </section>

      <section className="bg-forest-900 py-16 text-ivory sm:py-20">
        <div className="section-shell grid gap-10 lg:grid-cols-[1.1fr_0.9fr] lg:items-center">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-gold">
              How booking works
            </p>
            <h2 className="mt-2 font-display text-3xl sm:text-4xl">
              Three steps from canopy to harvest
            </h2>
            <ol className="mt-8 space-y-6">
              {[
                {
                  title: "Pick Your Tree",
                  body: "Browse real trees by variety and availability. Each card shows the physical tree ID, season, and price in INR.",
                },
                {
                  title: "Nurture with Us",
                  body: "Reserve this tree, nickname it, and follow dated farm photo updates through flowering, fruit set, ripening, and harvest.",
                },
                {
                  title: "Enjoy The Benefits",
                  body: "When fulfillment opens, choose pickup or delivery and receive the seasonal package fruit allocation from your tree.",
                },
              ].map((step, index) => (
                <li key={step.title} className="flex gap-4">
                  <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-gold/50 font-display text-gold">
                    {index + 1}
                  </span>
                  <div>
                    <p className="font-display text-xl text-gold">{step.title}</p>
                    <p className="mt-1 text-sm text-ivory/75">{step.body}</p>
                  </div>
                </li>
              ))}
            </ol>
          </div>
          <div className="relative aspect-[4/5] overflow-hidden rounded-3xl border border-gold/30">
            <Image
              src="/brand/pick-my-tree-banner.jpg"
              alt="Orchard photograph — sample"
              fill
              className="object-cover"
              sizes="(max-width: 1024px) 100vw, 40vw"
            />
            <div className="absolute left-4 top-4">
              <SampleBadge />
            </div>
          </div>
        </div>
      </section>

      <section className="bg-ivory-200 py-16 sm:py-20">
        <div className="section-shell grid gap-10 lg:grid-cols-2">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-gold-deep">
              Seasonal package
            </p>
            <h2 className="mt-2 font-display text-3xl text-forest-950">
              {seasonalPackage.name}
            </h2>
            <p className="mt-3 text-forest-800/80">
              ₹{seasonalPackage.priceInr.toLocaleString("en-IN")} ·{" "}
              {seasonalPackage.fruitAllocationNote}
            </p>
            <ul className="mt-6 space-y-3 text-sm text-forest-900">
              {seasonalPackage.includes.map((item) => (
                <li key={item} className="flex gap-2">
                  <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-gold" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
            <p className="mt-6 text-sm text-forest-800/70">
              Delivery within Tamil Nadu: ₹
              {seasonalPackage.deliveryChargeInr.toLocaleString("en-IN")}{" "}
              (selected when fulfillment opens).
            </p>
          </div>
          <div className="space-y-4 rounded-2xl border border-forest-800/10 bg-ivory p-6 shadow-soft">
            <div>
              <h3 className="font-display text-xl text-forest-950">
                Pickup, delivery & shortfalls
              </h3>
              <p className="mt-2 text-sm text-forest-800/75">
                Fulfillment opens near harvest. You choose orchard pickup or
                delivery. Projected harvest dates are estimates. Crop shortfalls
                follow the published shortage policy on your booking.
              </p>
            </div>
            <div className="rounded-xl bg-forest-900 p-4 text-sm text-ivory/85">
              <p className="font-semibold text-gold">Cancellation</p>
              <p className="mt-1">{seasonalPackage.cancellationPolicy}</p>
            </div>
            <div className="rounded-xl bg-forest-800 p-4 text-sm text-ivory/85">
              <p className="font-semibold text-gold">Crop shortfall</p>
              <p className="mt-1">{seasonalPackage.cropShortfallPolicy}</p>
            </div>
          </div>
        </div>
      </section>

      <section className="bg-ivory py-16 sm:py-20">
        <div className="section-shell">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-gold-deep">
                FAQ
              </p>
              <h2 className="mt-2 font-display text-3xl text-forest-950">
                Common questions
              </h2>
            </div>
            <Link href="/faq" className="text-sm font-semibold text-forest-700 hover:text-gold-deep">
              Full FAQ →
            </Link>
          </div>
          <div className="mt-8 grid gap-4 md:grid-cols-2">
            {faqItems.slice(0, 4).map((item) => (
              <article
                key={item.q}
                className="rounded-2xl border border-forest-800/10 bg-ivory-100 p-5"
              >
                <h3 className="font-display text-lg text-forest-950">{item.q}</h3>
                <p className="mt-2 text-sm text-forest-800/75">{item.a}</p>
              </article>
            ))}
          </div>
          <div className="mt-10 text-center">
            <Link href="/contact" className="btn-dark">
              Contact the farm
            </Link>
          </div>
        </div>
      </section>
    </>
  );
}
