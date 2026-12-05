import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import { SampleBadge } from "@/components/SampleBadge";
import { InventoryStatusPill } from "@/components/StatusPill";
import { getTreeDetail } from "@/lib/store";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ treeId: string }>;
}) {
  const { treeId } = await params;
  const detail = getTreeDetail(treeId);
  if (!detail) return { title: "Tree not found" };
  return { title: `${detail.tree.physicalId} · ${detail.tree.variety}` };
}

export default async function TreeDetailPage({
  params,
}: {
  params: Promise<{ treeId: string }>;
}) {
  const { treeId } = await params;
  const detail = getTreeDetail(treeId);
  if (!detail) notFound();

  const { tree, inventory, orchard, season, package: pkg } = detail;
  const canReserve = inventory.status === "available";

  return (
    <div className="bg-ivory pb-28 pt-10">
      <div className="section-shell grid gap-8 lg:grid-cols-[1.1fr_0.9fr]">
        <div className="relative aspect-[4/3] overflow-hidden rounded-3xl bg-forest-900 sm:aspect-[5/4]">
          <Image
            src={tree.photoUrl}
            alt={`${tree.physicalId} photo`}
            fill
            className="object-cover"
            priority
            sizes="(max-width: 1024px) 100vw, 55vw"
          />
          <div className="absolute left-4 top-4 flex flex-wrap gap-2">
            <InventoryStatusPill status={inventory.status} />
            {tree.photoIsSample ? <SampleBadge /> : null}
          </div>
        </div>

        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-gold-deep">
            {orchard.name}
          </p>
          <h1 className="mt-2 font-display text-4xl text-forest-950">
            {tree.physicalId}
          </h1>
          <p className="mt-2 text-lg text-forest-800">{tree.variety}</p>
          <p className="mt-1 text-sm text-forest-800/70">
            Public QR ID: {tree.publicId} · Age ~{tree.ageYears} years
          </p>

          <dl className="mt-8 grid grid-cols-2 gap-4 text-sm">
            <div className="rounded-xl bg-ivory-200 p-4">
              <dt className="text-xs uppercase tracking-wide text-forest-600">
                Season
              </dt>
              <dd className="mt-1 font-semibold">{season.name}</dd>
            </div>
            <div className="rounded-xl bg-ivory-200 p-4">
              <dt className="text-xs uppercase tracking-wide text-forest-600">
                Harvest window
              </dt>
              <dd className="mt-1 font-semibold">
                {season.harvestWindowStart} → {season.harvestWindowEnd}
                {season.harvestWindowIsEstimate ? (
                  <span className="mt-1 block text-xs font-normal text-forest-700">
                    Estimate
                  </span>
                ) : null}
              </dd>
            </div>
            <div className="rounded-xl bg-ivory-200 p-4">
              <dt className="text-xs uppercase tracking-wide text-forest-600">
                Package price
              </dt>
              <dd className="mt-1 font-display text-2xl">
                ₹{pkg.priceInr.toLocaleString("en-IN")}
              </dd>
            </div>
            <div className="rounded-xl bg-ivory-200 p-4">
              <dt className="text-xs uppercase tracking-wide text-forest-600">
                Projected yield
              </dt>
              <dd className="mt-1 font-semibold">
                ~{inventory.projectedYieldKg} kg{" "}
                <span className="text-xs font-normal">(estimate)</span>
              </dd>
            </div>
          </dl>

          <p className="mt-6 text-sm text-forest-800/80">{tree.notes}</p>

          <div className="mt-8 space-y-4 rounded-2xl border border-forest-800/10 bg-ivory-100 p-5">
            <h2 className="font-display text-xl">Package & policies</h2>
            <p className="text-sm text-forest-800/80">{pkg.fruitAllocationNote}</p>
            <p className="text-sm text-forest-800/80">
              Delivery charge: ₹{pkg.deliveryChargeInr.toLocaleString("en-IN")}{" "}
              (when fulfillment opens)
            </p>
            <p className="text-sm text-forest-800/80">
              <strong>Cancellation:</strong> {pkg.cancellationPolicy}
            </p>
            <p className="text-sm text-forest-800/80">
              <strong>Crop shortfall:</strong> {pkg.cropShortfallPolicy}
            </p>
            <p className="text-xs text-forest-700">
              Terms version: {pkg.termsVersion}
            </p>
          </div>

          <div className="mt-6 hidden gap-3 lg:flex">
            <Link href={`/t/${tree.publicId}`} className="btn-dark flex-1 text-center">
              Public QR page
            </Link>
            {canReserve ? (
              <Link href={`/reserve/${tree.id}`} className="btn-primary flex-1 text-center">
                Reserve this tree
              </Link>
            ) : (
              <button type="button" className="btn-primary flex-1" disabled>
                {inventory.status === "held"
                  ? "Temporarily held"
                  : inventory.status === "reserved"
                    ? "Already reserved"
                    : "Sold out"}
              </button>
            )}
          </div>
        </div>
      </div>

      <div className="fixed inset-x-0 bottom-0 z-30 border-t border-forest-800/15 bg-ivory/95 p-3 backdrop-blur lg:hidden">
        <div className="section-shell flex gap-2">
          <Link
            href={`/t/${tree.publicId}`}
            className="btn-dark flex-1 !py-3 text-center text-xs"
          >
            QR page
          </Link>
          {canReserve ? (
            <Link
              href={`/reserve/${tree.id}`}
              className="btn-primary flex-[1.4] !py-3 text-center text-xs"
            >
              Reserve this tree
            </Link>
          ) : (
            <button type="button" className="btn-primary flex-[1.4] !py-3 text-xs" disabled>
              Unavailable
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
