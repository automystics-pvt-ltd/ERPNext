import { notFound } from "next/navigation";
import { PrintableQr } from "@/components/PrintableQr";
import { getPublicTree } from "@/lib/store";

export default async function PrintQrPage({
  params,
}: {
  params: Promise<{ treePublicId: string }>;
}) {
  const { treePublicId } = await params;
  const tree = getPublicTree(treePublicId);
  if (!tree) notFound();

  const origin =
    process.env.NEXT_PUBLIC_APP_URL?.replace(/\/$/, "") ||
    "http://localhost:3000";
  const url = `${origin}/t/${tree.publicId}`;

  return (
    <div className="bg-ivory pb-16 pt-10 print:bg-white print:p-0">
      <div className="section-shell max-w-lg print:max-w-none">
        <p className="mb-4 text-sm text-forest-800/70 print:hidden">
          Printable QR tag for physical trees. Preview of the public page URL.
        </p>
        <PrintableQr
          physicalId={tree.physicalId}
          variety={tree.variety}
          orchardName={tree.orchardName}
          url={url}
        />
      </div>
    </div>
  );
}
