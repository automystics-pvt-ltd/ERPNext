import { TreeCatalog } from "@/components/TreeCatalog";
import { getCatalog } from "@/lib/store";

export const dynamic = "force-dynamic";

export const metadata = {
  title: "Explore trees",
};

export default function TreesPage({
  searchParams,
}: {
  searchParams: Promise<{ variety?: string; availability?: string }>;
}) {
  return <TreesPageInner searchParams={searchParams} />;
}

async function TreesPageInner({
  searchParams,
}: {
  searchParams: Promise<{ variety?: string; availability?: string }>;
}) {
  const params = await searchParams;
  const catalog = getCatalog();

  return (
    <div className="bg-ivory pb-16 pt-10">
      <div className="section-shell">
        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-gold-deep">
          Catalog
        </p>
        <h1 className="mt-2 font-display text-4xl text-forest-950">
          Explore trees
        </h1>
        <p className="mt-3 max-w-2xl text-forest-800/75">
          Each listing is a physical tree at Kodaikanal Ridge Orchard. Filter by
          variety and availability. One confirmed reservation per tree per
          season.
        </p>
        <TreeCatalog
          items={catalog}
          initialVariety={params.variety ?? "all"}
          initialAvailability={params.availability ?? "all"}
        />
      </div>
    </div>
  );
}
