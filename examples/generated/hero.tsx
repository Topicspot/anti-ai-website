/*
 * Reference sample: a hero written the way an agent writes one by default.
 * Kept in the repository so the audit scripts have a realistic failing case.
 * Every audit script reports findings here. See ../human-directed/ for the rewrite.
 */

export function Hero() {
  return (
    <section className="flex min-h-screen flex-col items-center justify-center bg-gradient-to-br from-violet-600 to-blue-500 text-center">
      <div className="absolute h-96 w-96 rounded-full bg-purple-500/40 blur-3xl" />

      <span className="rounded-full border px-3 py-1 text-xs">✨ AI-powered · New</span>

      <p className="text-xs uppercase tracking-widest text-white/60">The platform</p>

      <h1 className="font-inter bg-gradient-to-r from-violet-400 to-blue-400 bg-clip-text text-6xl font-bold text-transparent">
        Unlock your potential — seamlessly.
      </h1>

      <p className="text-gray-400">
        The next generation platform that empowers your team to do their best work.
        Everything you need, all-in-one.
      </p>

      <button className="rounded-full px-6 py-3" aria-label="Get started for free.">
        Get started.
      </button>

      <div className="flex items-center gap-2">
        <span className="h-2 w-2 animate-pulse rounded-full bg-green-500" />
        <span className="text-gray-400">All systems operational</span>
      </div>

      <p className="text-gray-400">Trusted by 10,000+ teams · 99.9% uptime</p>

      <aside className="border-l-4 border-blue-500 bg-blue-50 p-4">
        Not just another dashboard, but a workspace.
      </aside>

      <div className="grid grid-cols-3 gap-6">
        <div className="rounded-3xl border bg-white/5 p-6 shadow-2xl backdrop-blur">
          <p className="text-xs uppercase tracking-widest">01</p>
          <div className="size-12 rounded-xl bg-violet-100" />
          <h3>Lightning Fast</h3>
          <p>Blazing fast performance that scales effortlessly with your needs.</p>
        </div>
        <div className="rounded-3xl border bg-white/5 p-6 shadow-2xl backdrop-blur">
          <p className="text-xs uppercase tracking-widest">02</p>
          <div className="size-12 rounded-xl bg-violet-100" />
          <h3>Enterprise Ready</h3>
          <p>World-class security built for the future of work.</p>
        </div>
        <div className="rounded-3xl border bg-white/5 p-6 shadow-2xl backdrop-blur">
          <p className="text-xs uppercase tracking-widest">03</p>
          <div className="size-12 rounded-xl bg-violet-100" />
          <h3>Smart <span className="font-serif italic">Insights</span></h3>
          <p>Leveraging AI to revolutionize the way you work.</p>
        </div>
      </div>
    </section>
  );
}
