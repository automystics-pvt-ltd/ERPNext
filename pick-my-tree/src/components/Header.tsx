"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";

const links = [
  { href: "/trees", label: "Explore trees" },
  { href: "/my-tree", label: "My Tree" },
  { href: "/faq", label: "FAQ" },
  { href: "/contact", label: "Contact" },
];

export function Header() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  return (
    <header className="sticky top-0 z-40 border-b border-forest-800/40 bg-forest-950/90 text-ivory backdrop-blur-md">
      <div className="section-shell flex h-16 items-center justify-between gap-4">
        <Link href="/" className="group flex items-center gap-2">
          <span className="font-display text-xl tracking-tight text-ivory">
            Pick <span className="text-gold">My Tree</span>
          </span>
        </Link>

        <nav className="hidden items-center gap-6 md:flex" aria-label="Primary">
          {links.map((link) => {
            const active = pathname === link.href || pathname.startsWith(`${link.href}/`);
            return (
              <Link
                key={link.href}
                href={link.href}
                className={`text-sm transition hover:text-gold ${
                  active ? "text-gold" : "text-ivory/85"
                }`}
              >
                {link.label}
              </Link>
            );
          })}
          <Link href="/auth" className="btn-primary !py-2 !text-xs">
            Sign in
          </Link>
        </nav>

        <button
          type="button"
          className="inline-flex h-10 w-10 items-center justify-center rounded-md border border-ivory/30 md:hidden"
          aria-expanded={open}
          aria-controls="mobile-nav"
          onClick={() => setOpen((v) => !v)}
        >
          <span className="sr-only">Menu</span>
          <span className="flex flex-col gap-1.5" aria-hidden>
            <span className="block h-0.5 w-5 bg-ivory" />
            <span className="block h-0.5 w-5 bg-ivory" />
            <span className="block h-0.5 w-5 bg-ivory" />
          </span>
        </button>
      </div>

      {open ? (
        <div id="mobile-nav" className="border-t border-ivory/10 md:hidden">
          <nav className="section-shell flex flex-col gap-1 py-3" aria-label="Mobile">
            {links.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className="rounded-md px-3 py-3 text-sm text-ivory/90 hover:bg-forest-800"
                onClick={() => setOpen(false)}
              >
                {link.label}
              </Link>
            ))}
            <Link
              href="/auth"
              className="btn-primary mt-2"
              onClick={() => setOpen(false)}
            >
              Sign in
            </Link>
          </nav>
        </div>
      ) : null}
    </header>
  );
}
