"use client";

import { useMemo, useState, useTransition } from "react";
import type { Package, Season, Tree, TreeSeasonInventory, Orchard } from "@/lib/types";
import { TreeCard } from "./TreeCard";

type Item = {
  tree: Tree;
  inventory: TreeSeasonInventory;
  orchard: Orchard;
  season: Season;
  package: Package;
};

export function TreeCatalog({
  items,
  initialVariety,
  initialAvailability,
}: {
  items: Item[];
  initialVariety: string;
  initialAvailability: string;
}) {
  const [variety, setVariety] = useState(initialVariety);
  const [availability, setAvailability] = useState(initialAvailability);
  const [pending, startTransition] = useTransition();

  const filtered = useMemo(() => {
    return items.filter((item) => {
      const varietyOk =
        variety === "all" ||
        (variety === "mango" && item.tree.variety.startsWith("Mango")) ||
        (variety === "guava" && item.tree.variety === "Guava");
      const availabilityOk =
        availability === "all" || item.inventory.status === availability;
      return varietyOk && availabilityOk;
    });
  }, [items, variety, availability]);

  return (
    <div className="mt-8">
      <div className="flex flex-col gap-3 rounded-2xl border border-forest-800/10 bg-ivory-100 p-4 sm:flex-row sm:items-end sm:justify-between">
        <div className="grid flex-1 gap-3 sm:grid-cols-2">
          <label className="block text-sm">
            <span className="mb-1 block text-xs font-semibold uppercase tracking-wide text-forest-700">
              Variety
            </span>
            <select
              className="w-full rounded-md border border-forest-800/15 bg-ivory px-3 py-2.5"
              value={variety}
              onChange={(e) =>
                startTransition(() => setVariety(e.target.value))
              }
            >
              <option value="all">All varieties</option>
              <option value="mango">Mango (Banganapalli)</option>
              <option value="guava">Guava</option>
            </select>
          </label>
          <label className="block text-sm">
            <span className="mb-1 block text-xs font-semibold uppercase tracking-wide text-forest-700">
              Availability
            </span>
            <select
              className="w-full rounded-md border border-forest-800/15 bg-ivory px-3 py-2.5"
              value={availability}
              onChange={(e) =>
                startTransition(() => setAvailability(e.target.value))
              }
            >
              <option value="all">All statuses</option>
              <option value="available">Available</option>
              <option value="held">On hold</option>
              <option value="reserved">Reserved</option>
              <option value="sold_out">Sold out</option>
            </select>
          </label>
        </div>
        <p className="text-sm text-forest-800/70" aria-live="polite">
          {pending ? "Updating…" : `${filtered.length} tree${filtered.length === 1 ? "" : "s"}`}
        </p>
      </div>

      {pending ? (
        <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3" aria-busy>
          {[1, 2, 3].map((n) => (
            <div
              key={n}
              className="h-80 animate-shimmer rounded-2xl bg-gradient-to-r from-ivory-200 via-ivory-300 to-ivory-200 bg-[length:200%_100%]"
            />
          ))}
        </div>
      ) : filtered.length === 0 ? (
        <div className="mt-10 rounded-2xl border border-dashed border-forest-800/20 bg-ivory-100 px-6 py-16 text-center">
          <p className="font-display text-2xl text-forest-950">No trees match</p>
          <p className="mt-2 text-sm text-forest-800/70">
            Try clearing filters or check back when new seasons open.
          </p>
          <button
            type="button"
            className="btn-dark mt-6"
            onClick={() => {
              setVariety("all");
              setAvailability("all");
            }}
          >
            Clear filters
          </button>
        </div>
      ) : (
        <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {filtered.map((item) => (
            <TreeCard key={item.tree.id} {...item} />
          ))}
        </div>
      )}
    </div>
  );
}
