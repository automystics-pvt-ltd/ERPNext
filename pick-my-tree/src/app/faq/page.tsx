import Link from "next/link";
import { faqItems } from "@/lib/seed";

export const metadata = {
  title: "FAQ",
};

export default function FaqPage() {
  return (
    <div className="bg-ivory pb-16 pt-10">
      <div className="section-shell max-w-3xl">
        <h1 className="font-display text-4xl text-forest-950">FAQ</h1>
        <p className="mt-3 text-forest-800/75">
          Answers for the Tamil Nadu launch orchard. Policies shown here are
          sample/configurable content for Phase 1.
        </p>
        <div className="mt-10 space-y-4">
          {faqItems.map((item) => (
            <details
              key={item.q}
              className="group rounded-2xl border border-forest-800/10 bg-ivory-100 p-5 open:shadow-soft"
            >
              <summary className="cursor-pointer list-none font-display text-xl text-forest-950 marker:content-none">
                {item.q}
              </summary>
              <p className="mt-3 text-sm text-forest-800/80">{item.a}</p>
            </details>
          ))}
        </div>
        <Link href="/contact" className="btn-dark mt-10 inline-flex">
          Still need help? Contact us
        </Link>
      </div>
    </div>
  );
}
