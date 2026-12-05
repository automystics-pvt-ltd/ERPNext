import type { InventoryStatus, ReservationStatus } from "@/lib/types";

const inventoryStyles: Record<InventoryStatus, string> = {
  available: "bg-leaf/20 text-leaf",
  held: "bg-gold/20 text-gold-deep",
  reserved: "bg-forest-700 text-ivory",
  sold_out: "bg-forest-900/10 text-forest-800",
};

const reservationStyles: Record<ReservationStatus, string> = {
  pending: "bg-ivory-300 text-forest-800",
  held: "bg-gold/20 text-gold-deep",
  confirmed: "bg-leaf/20 text-leaf",
  failed: "bg-red-100 text-red-800",
  cancelled: "bg-forest-900/10 text-forest-800",
  refunded: "bg-amber-100 text-amber-900",
};

export function InventoryStatusPill({ status }: { status: InventoryStatus }) {
  const label =
    status === "sold_out"
      ? "Sold out"
      : status === "held"
        ? "On hold"
        : status.charAt(0).toUpperCase() + status.slice(1);
  return (
    <span className={`status-pill ${inventoryStyles[status]}`}>{label}</span>
  );
}

export function ReservationStatusPill({
  status,
}: {
  status: ReservationStatus;
}) {
  return (
    <span className={`status-pill ${reservationStyles[status]}`}>
      {status}
    </span>
  );
}
