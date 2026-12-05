import { notFound } from "next/navigation";
import { ReserveCheckout } from "@/components/ReserveCheckout";
import { getTreeDetail } from "@/lib/store";

export const metadata = {
  title: "Reserve this tree",
};

export default async function ReservePage({
  params,
}: {
  params: Promise<{ treeId: string }>;
}) {
  const { treeId } = await params;
  const detail = getTreeDetail(treeId);
  if (!detail) notFound();

  return (
    <div className="bg-ivory pb-16 pt-10">
      <div className="section-shell max-w-2xl">
        <p className="sample-badge mb-4">Demo checkout · Sample data</p>
        <h1 className="font-display text-4xl text-forest-950">
          Reserve this tree
        </h1>
        <p className="mt-2 text-forest-800/75">
          {detail.tree.physicalId} · {detail.tree.variety} ·{" "}
          {detail.season.name}
        </p>
        <ReserveCheckout
          treeId={detail.tree.id}
          physicalId={detail.tree.physicalId}
          priceInr={detail.package.priceInr}
          holdMinutes={detail.package.holdMinutes}
          termsVersion={detail.package.termsVersion}
          cancellationPolicy={detail.package.cancellationPolicy}
          cropShortfallPolicy={detail.package.cropShortfallPolicy}
          fruitAllocationNote={detail.package.fruitAllocationNote}
          deliveryChargeInr={detail.package.deliveryChargeInr}
          status={detail.inventory.status}
        />
      </div>
    </div>
  );
}
