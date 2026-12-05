"use client";

import Image from "next/image";
import Link from "next/link";
import { useEffect, useState } from "react";

export function CinematicHero() {
  const [reduceMotion, setReduceMotion] = useState(false);
  const [videoReady, setVideoReady] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => setReduceMotion(mq.matches);
    update();
    mq.addEventListener("change", update);
    return () => mq.removeEventListener("change", update);
  }, []);

  return (
    <section className="relative isolate min-h-[100svh] overflow-hidden bg-forest-950 text-ivory">
      {!reduceMotion ? (
        <video
          className={`absolute inset-0 h-full w-full object-cover object-[center_35%] transition-opacity duration-700 ${
            videoReady ? "opacity-100" : "opacity-0"
          }`}
          autoPlay
          muted
          loop
          playsInline
          poster="/brand/pick-my-tree-banner.jpg"
          onCanPlay={() => setVideoReady(true)}
        >
          <source src="/videos/hero-orchard.mp4" type="video/mp4" />
        </video>
      ) : null}

      <Image
        src="/brand/pick-my-tree-banner.jpg"
        alt="Pick My Tree orchard landscape"
        fill
        priority
        className={`object-cover object-[center_35%] ${
          reduceMotion || !videoReady
            ? "opacity-100 animate-kenburns"
            : "opacity-0"
        }`}
        sizes="100vw"
      />

      <div className="absolute inset-0 bg-forest-950/55" />
      <div className="absolute inset-0 bg-gradient-to-r from-forest-950/80 via-forest-950/45 to-forest-950/20" />
      <div className="absolute inset-0 bg-gradient-to-t from-forest-950/90 via-transparent to-forest-950/40" />

      <div className="section-shell relative z-10 flex min-h-[100svh] flex-col justify-end pb-16 pt-28 sm:justify-center sm:pb-24">
        <div className="max-w-xl animate-fadeUp rounded-3xl bg-forest-950/35 p-5 backdrop-blur-[2px] sm:bg-transparent sm:p-0 sm:backdrop-blur-0">
          <p className="font-display text-4xl leading-none tracking-tight drop-shadow-sm sm:text-6xl lg:text-7xl">
            Pick <span className="text-gold">My Tree</span>
          </p>
          <div className="mt-3 h-px w-24 bg-gradient-to-r from-gold to-transparent" />
          <h1 className="mt-6 max-w-xl font-display text-2xl leading-snug text-ivory drop-shadow-sm sm:text-3xl lg:text-4xl">
            Pick your tree. Follow its season.
          </h1>
          <p className="mt-4 max-w-lg text-base text-ivory/90 sm:text-lg">
            Reserve a specific fruit tree in our Tamil Nadu orchard, give it a
            nickname, and receive the harvest from that tree.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link href="/trees" className="btn-primary">
              Explore trees
            </Link>
            <Link href="/faq" className="btn-secondary">
              How it works
            </Link>
          </div>
          <p className="mt-6 text-xs uppercase tracking-[0.16em] text-ivory/60">
            Cinematic orchard film · Sample launch orchard
          </p>
        </div>
      </div>
    </section>
  );
}
