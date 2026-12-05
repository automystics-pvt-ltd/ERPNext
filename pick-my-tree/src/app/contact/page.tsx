export const metadata = {
  title: "Contact",
};

export default function ContactPage() {
  return (
    <div className="bg-ivory pb-16 pt-10">
      <div className="section-shell max-w-2xl">
        <h1 className="font-display text-4xl text-forest-950">Contact</h1>
        <p className="mt-3 text-forest-800/75">
          Reach the Pick My Tree farm team for booking support, orchard visits,
          and fulfillment questions.
        </p>
        <div className="mt-8 space-y-4 rounded-2xl border border-forest-800/10 bg-ivory-100 p-6">
          <p>
            <span className="text-xs font-semibold uppercase tracking-wide text-gold-deep">
              Orchard
            </span>
            <br />
            Kodaikanal Ridge Orchard
            <br />
            Dindigul District, Tamil Nadu, India
          </p>
          <p>
            <span className="text-xs font-semibold uppercase tracking-wide text-gold-deep">
              Email
            </span>
            <br />
            hello@pickmytree.example
          </p>
          <p>
            <span className="text-xs font-semibold uppercase tracking-wide text-gold-deep">
              Phone
            </span>
            <br />
            +91 90000 12345
          </p>
          <p className="sample-badge">Sample contact details</p>
        </div>
        <form className="mt-8 space-y-4 rounded-2xl border border-forest-800/10 bg-ivory p-6 shadow-soft">
          <p className="text-sm text-forest-800/70">
            Demo form — messages are not sent in Phase 1.
          </p>
          <label className="block text-sm">
            <span className="mb-1 block font-semibold">Name</span>
            <input
              className="w-full rounded-md border border-forest-800/15 bg-ivory-100 px-3 py-2.5"
              placeholder="Your name"
            />
          </label>
          <label className="block text-sm">
            <span className="mb-1 block font-semibold">Email</span>
            <input
              type="email"
              className="w-full rounded-md border border-forest-800/15 bg-ivory-100 px-3 py-2.5"
              placeholder="you@example.com"
            />
          </label>
          <label className="block text-sm">
            <span className="mb-1 block font-semibold">Message</span>
            <textarea
              className="min-h-28 w-full rounded-md border border-forest-800/15 bg-ivory-100 px-3 py-2.5"
              placeholder="How can we help?"
            />
          </label>
          <button type="button" className="btn-primary" disabled>
            Send (coming in Phase 3)
          </button>
        </form>
      </div>
    </div>
  );
}
