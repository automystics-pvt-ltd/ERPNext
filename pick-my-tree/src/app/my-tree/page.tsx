import Image from "next/image";
import Link from "next/link";
import { SampleBadge } from "@/components/SampleBadge";
import { ReservationStatusPill } from "@/components/StatusPill";
import { getMyReservations, getSession } from "@/lib/store";

export const dynamic = "force-dynamic";

export const metadata = {
  title: "My Tree",
};

export default function MyTreePage() {
  const session = getSession();
  const bookings = getMyReservations();

  return (
    <div className="bg-ivory pb-16 pt-10">
      <div className="section-shell">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.18em] text-gold-deep">
              Customer dashboard
            </p>
            <h1 className="mt-2 font-display text-4xl text-forest-950">My Tree</h1>
            <p className="mt-2 text-forest-800/75">
              {session
                ? `Signed in as ${session.name} (${session.email}) — demo session`
                : "No demo session. Sign in to see your reservations."}
            </p>
          </div>
          <Link href="/auth" className="btn-dark !py-2.5 text-xs">
            Manage demo auth
          </Link>
        </div>

        {!session ? (
          <div className="mt-10 rounded-2xl border border-dashed border-forest-800/20 bg-ivory-100 px-6 py-16 text-center">
            <p className="font-display text-2xl">Sign in to view your tree</p>
            <Link href="/auth" className="btn-primary mt-6 inline-flex">
              Demo sign in
            </Link>
          </div>
        ) : bookings.length === 0 ? (
          <div className="mt-10 rounded-2xl border border-dashed border-forest-800/20 bg-ivory-100 px-6 py-16 text-center">
            <p className="font-display text-2xl">No reservations yet</p>
            <Link href="/trees" className="btn-primary mt-6 inline-flex">
              Explore trees
            </Link>
          </div>
        ) : (
          <div className="mt-10 space-y-8">
            {bookings.map(
              ({
                reservation,
                tree,
                orchard,
                season,
                package: pkg,
                harvestUpdates,
                fulfillment,
                payment,
              }) => (
                <article
                  key={reservation.id}
                  className="overflow-hidden rounded-3xl border border-forest-800/10 bg-ivory-100 shadow-soft"
                >
                  <div className="grid gap-0 lg:grid-cols-[0.9fr_1.1fr]">
                    <div className="relative min-h-56 bg-forest-900">
                      <Image
                        src={tree.photoUrl}
                        alt={tree.physicalId}
                        fill
                        className="object-cover"
                        sizes="(max-width: 1024px) 100vw, 40vw"
                      />
                      <div className="absolute left-4 top-4 flex gap-2">
                        <ReservationStatusPill status={reservation.status} />
                        <SampleBadge />
                      </div>
                    </div>
                    <div className="p-6">
                      <p className="text-xs uppercase tracking-[0.14em] text-forest-600">
                        Nickname
                      </p>
                      <h2 className="font-display text-3xl text-forest-950">
                        {reservation.nickname}
                      </h2>
                      <p className="mt-2 text-sm text-forest-800/80">
                        Physical ID {tree.physicalId} · {tree.variety}
                        <br />
                        {orchard.name} · {season.name}
                      </p>
                      {reservation.confirmationCode ? (
                        <p className="mt-3 text-sm font-semibold text-forest-900">
                          Confirmation: {reservation.confirmationCode}
                        </p>
                      ) : null}
                      <p className="mt-2 text-sm text-forest-800/70">
                        Terms accepted: {reservation.termsVersionAccepted}
                      </p>
                      <p className="mt-1 text-sm text-forest-800/70">
                        Payment: {payment?.status ?? "n/a"} ({payment?.note ?? "—"})
                      </p>
                      <p className="mt-4 text-sm text-forest-800/80">
                        Fulfillment: {fulfillment?.status.replaceAll("_", " ") ?? "n/a"}{" "}
                        · method {fulfillment?.method ?? "unset"}
                      </p>
                      <p className="mt-1 text-xs text-forest-700">
                        Pickup/delivery selection opens near harvest (Phase 3).
                        Package allocation: {pkg.fruitAllocationNote}
                      </p>
                      <Link
                        href={`/t/${tree.publicId}`}
                        className="mt-4 inline-block text-sm font-semibold text-gold-deep hover:underline"
                      >
                        Public QR page →
                      </Link>
                    </div>
                  </div>

                  <div className="border-t border-forest-800/10 p-6">
                    <h3 className="font-display text-xl">Season photo timeline</h3>
                    <p className="mt-1 text-sm text-forest-800/70">
                      Flowering → fruit set → ripening → harvest
                    </p>
                    <ol className="mt-6 space-y-4">
                      {harvestUpdates.length === 0 ? (
                        <li className="rounded-xl bg-ivory p-4 text-sm text-forest-800/70">
                          No published updates yet for this tree.
                        </li>
                      ) : (
                        harvestUpdates.map((update) => (
                          <li
                            key={update.id}
                            className="grid gap-4 rounded-xl bg-ivory p-4 sm:grid-cols-[120px_1fr]"
                          >
                            <div className="relative aspect-square overflow-hidden rounded-lg bg-forest-900">
                              <Image
                                src={update.photoUrl}
                                alt={update.title}
                                fill
                                className="object-cover"
                                sizes="120px"
                              />
                            </div>
                            <div>
                              <p className="text-xs uppercase tracking-wide text-gold-deep">
                                {update.milestone.replaceAll("_", " ")} · {update.takenOn}
                              </p>
                              <p className="font-display text-lg">{update.title}</p>
                              <p className="mt-1 text-sm text-forest-800/75">
                                {update.caption}
                              </p>
                              {update.isSample ? <SampleBadge className="mt-2" /> : null}
                            </div>
                          </li>
                        ))
                      )}
                    </ol>
                  </div>
                </article>
              ),
            )}
          </div>
        )}
      </div>
    </div>
  );
}
