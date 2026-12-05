import Link from "next/link";
import { trees } from "@/lib/seed";

export const dynamic = "force-dynamic";

export const metadata = {
  title: "Farm admin",
};

export default function AdminPage() {
  return (
    <div className="bg-ivory pb-16 pt-10">
      <div className="section-shell">
        <p className="sample-badge mb-4">Phase 2 stub · role-based admin coming soon</p>
        <h1 className="font-display text-4xl text-forest-950">Farm admin</h1>
        <p className="mt-3 max-w-2xl text-forest-800/75">
          Owner/admin and farm staff will manage orchards, trees, photos,
          seasons, packages, inventory, prices, harvest updates, bookings, and
          fulfillment here. Phase 1 only exposes printable QR links.
        </p>

        <div className="mt-10 overflow-hidden rounded-2xl border border-forest-800/10">
          <table className="w-full text-left text-sm">
            <thead className="bg-forest-900 text-ivory">
              <tr>
                <th className="px-4 py-3 font-semibold">Tree ID</th>
                <th className="px-4 py-3 font-semibold">Variety</th>
                <th className="px-4 py-3 font-semibold">Public QR</th>
                <th className="px-4 py-3 font-semibold">Print</th>
              </tr>
            </thead>
            <tbody className="bg-ivory">
              {trees.map((tree) => (
                <tr key={tree.id} className="border-t border-forest-800/10">
                  <td className="px-4 py-3 font-medium">{tree.physicalId}</td>
                  <td className="px-4 py-3">{tree.variety}</td>
                  <td className="px-4 py-3">
                    <Link
                      href={`/t/${tree.publicId}`}
                      className="text-gold-deep hover:underline"
                    >
                      /t/{tree.publicId}
                    </Link>
                  </td>
                  <td className="px-4 py-3">
                    <Link
                      href={`/admin/print-qr/${tree.publicId}`}
                      className="font-semibold text-forest-800 hover:text-gold-deep"
                    >
                      Print tag
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
