import Link from "next/link";

export function Footer() {
  return (
    <footer className="border-t border-forest-800 bg-forest-950 text-ivory">
      <div className="section-shell grid gap-8 py-12 md:grid-cols-3">
        <div>
          <p className="font-display text-2xl">
            Pick <span className="text-gold">My Tree</span>
          </p>
          <p className="mt-3 max-w-sm text-sm text-ivory/75">
            Reserve a specific orchard tree in Tamil Nadu, follow its season,
            and receive the harvest benefit from your tree.
          </p>
          <p className="sample-badge mt-4">Sample data orchard</p>
        </div>
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-gold">
            Explore
          </p>
          <ul className="mt-3 space-y-2 text-sm text-ivory/80">
            <li>
              <Link href="/trees" className="hover:text-gold">
                Explore trees
              </Link>
            </li>
            <li>
              <Link href="/my-tree" className="hover:text-gold">
                My Tree
              </Link>
            </li>
            <li>
              <Link href="/faq" className="hover:text-gold">
                FAQ
              </Link>
            </li>
            <li>
              <Link href="/contact" className="hover:text-gold">
                Contact
              </Link>
            </li>
          </ul>
        </div>
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-gold">
            Launch orchard
          </p>
          <p className="mt-3 text-sm text-ivory/80">
            Kodaikanal Ridge Orchard
            <br />
            Dindigul District, Tamil Nadu
          </p>
          <Link
            href="/admin"
            className="mt-4 inline-block text-sm text-ivory/60 hover:text-gold"
          >
            Farm admin (Phase 2 stub)
          </Link>
        </div>
      </div>
      <div className="border-t border-ivory/10 py-4 text-center text-xs text-ivory/50">
        Pick My Tree Phase 1 MVP — demo booking & sample data
      </div>
    </footer>
  );
}
