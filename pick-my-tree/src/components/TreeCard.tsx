import Image from "next/image";
import Link from "next/link";
import type { Package, Season, Tree, TreeSeasonInventory } from "@/lib/types";
import { InventoryStatusPill } from "./StatusPill";
import { SampleBadge } from "./SampleBadge";

export function TreeCard({
  tree,
  inventory,
  season,
  package: pkg,
}: {
  tree: Tree;
  inventory: TreeSeasonInventory;
  season: Season;
  package: Package;
}) {
  const canReserve = inventory.status === "available";

  return (
    <article className="group flex flex-col overflow-hidden rounded-2xl border border-forest-800/10 bg-ivory shadow-soft transition hover:-translate-y-0.5 hover:border-gold/40">
      <div className="relative aspect-[4/3] overflow-hidden bg-forest-900">
        <Image
          src={tree.photoUrl}
          alt={`${tree.physicalId} — ${tree.variety}`}
          fill
          className="object-cover transition duration-700 group-hover:scale-105 motion-safe-kenburns"
          sizes="(max-width: 768px) 100vw, 33vw"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-forest-950/70 via-transparent to-transparent" />
        <div className="absolute left-3 top-3 flex flex-wrap gap-2">
          <InventoryStatusPill status={inventory.status} />
          {tree.photoIsSample ? <SampleBadge /> : null}
        </div>
        <p className="absolute bottom-3 left-3 font-display text-lg text-ivory">
          {tree.physicalId}
        </p>
      </div>

      <div className="flex flex-1 flex-col gap-3 p-4">
        <div>
          <p className="text-xs uppercase tracking-[0.14em] text-forest-600">
            {tree.variety}
          </p>
          <p className="mt-1 text-sm text-forest-800/80">{season.name}</p>
        </div>
        <p className="font-display text-2xl text-forest-950">
          ₹{pkg.priceInr.toLocaleString("en-IN")}
        </p>
        <p className="line-clamp-2 text-sm text-forest-800/70">{tree.notes}</p>
        <div className="mt-auto flex gap-2 pt-2">
          <Link
            href={`/trees/${tree.id}`}
            className="btn-dark flex-1 !py-2.5 text-center text-xs"
          >
            View tree
          </Link>
          {canReserve ? (
            <Link
              href={`/reserve/${tree.id}`}
              className="btn-primary flex-1 !py-2.5 text-center text-xs"
            >
              Reserve this tree
            </Link>
          ) : null}
        </div>
      </div>
    </article>
  );
}
