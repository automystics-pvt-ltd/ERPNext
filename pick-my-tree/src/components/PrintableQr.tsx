"use client";

export function PrintableQr({
  physicalId,
  variety,
  orchardName,
  url,
}: {
  physicalId: string;
  variety: string;
  orchardName: string;
  url: string;
}) {
  const qrSrc = `https://api.qrserver.com/v1/create-qr-code/?size=220x220&data=${encodeURIComponent(url)}`;

  return (
    <div className="rounded-3xl border-2 border-gold bg-ivory p-8 text-center shadow-soft print:border print:shadow-none">
      <p className="font-display text-2xl text-forest-950">
        Pick <span className="text-gold-deep">My Tree</span>
      </p>
      <p className="mt-1 text-xs uppercase tracking-[0.18em] text-forest-600">
        Tree booked tag
      </p>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={qrSrc}
        alt={`QR code for ${physicalId}`}
        width={220}
        height={220}
        className="mx-auto mt-6 rounded-lg border border-forest-800/10 bg-white p-2"
      />
      <p className="mt-6 font-display text-3xl text-forest-950">{physicalId}</p>
      <p className="mt-1 text-sm text-forest-800">{variety}</p>
      <p className="mt-1 text-xs text-forest-700">{orchardName}</p>
      <p className="mt-4 break-all text-[10px] text-forest-600">{url}</p>
      <button
        type="button"
        className="btn-dark mt-6 print:hidden"
        onClick={() => window.print()}
      >
        Print tag
      </button>
    </div>
  );
}
