import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import { SampleBadge } from "@/components/SampleBadge";
import { getPublicTree } from "@/lib/store";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ treePublicId: string }>;
}) {
  const { treePublicId } = await params;
  const tree = getPublicTree(treePublicId);
  if (!tree) return { title: "Tree QR" };
  return { title: `${tree.physicalId} · Public tree` };
}

export default async function PublicTreeQrPage({
  params,
}: {
  params: Promise<{ treePublicId: string }>;
}) {
  const { treePublicId } = await params;
  const tree = getPublicTree(treePublicId);
  if (!tree) notFound();

  return (
    <div className="bg-forest-950 pb-16 pt-10 text-ivory">
      <div className="section-shell max-w-3xl">
        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-gold">
          Public tree tag
        </p>
        <h1 className="mt-2 font-display text-4xl">{tree.physicalId}</h1>
        <p className="mt-2 text-ivory/75">
          Stable public page for QR tags — valid across seasons. Customer names,
          contacts, addresses, and booking details stay private.
        </p>

        <div className="mt-8 overflow-hidden rounded-3xl border border-gold/30 bg-forest-900">
          <div className="relative aspect-[16/10]">
            <Image
              src={tree.approvedPublicPhotoUrls[0] ?? "/brand/pick-my-tree-banner.jpg"}
              alt={`${tree.physicalId} approved public photo`}
              fill
              className="object-cover"
              priority
              sizes="(max-width: 768px) 100vw, 768px"
            />
            <div className="absolute left-4 top-4">
              <SampleBadge />
            </div>
          </div>
          <div className="grid gap-4 p-6 sm:grid-cols-2">
            <div>
              <p className="text-xs uppercase tracking-wide text-gold">Variety</p>
              <p className="mt-1 text-lg">{tree.variety}</p>
            </div>
            <div>
              <p className="text-xs uppercase tracking-wide text-gold">Orchard</p>
              <p className="mt-1 text-lg">{tree.orchardName}</p>
              <p className="text-sm text-ivory/65">{tree.orchardLocation}</p>
            </div>
            <div>
              <p className="text-xs uppercase tracking-wide text-gold">Season</p>
              <p className="mt-1">{tree.currentSeasonName}</p>
            </div>
            <div>
              <p className="text-xs uppercase tracking-wide text-gold">Availability</p>
              <p className="mt-1">{tree.availabilityLabel}</p>
            </div>
          </div>
        </div>

        <div className="mt-6 rounded-2xl border border-ivory/15 bg-forest-900/80 p-5 text-sm text-ivory/70">
          <p className="font-semibold text-gold">Privacy boundary</p>
          <p className="mt-2">
            This public QR page intentionally omits customer identity, phone,
            email, delivery address, nickname, payment, and reservation status
            beyond a high-level availability label.
          </p>
          <p className="mt-2">{tree.sampleLabel}</p>
        </div>

        <div className="mt-8 flex flex-wrap gap-3">
          <Link href="/trees" className="btn-primary">
            Explore trees
          </Link>
          <Link
            href={`/admin/print-qr/${tree.publicId}`}
            className="btn-secondary"
          >
            Printable QR tag
          </Link>
        </div>
      </div>
    </div>
  );
}
