/*
 * The same hero after art direction. Product: a dispatch tool for freight brokers.
 * Direction: a shipping manifest. Left-aligned, tabular, one accent taken from the
 * safety orange used on trailer markings. No decoration that does not carry meaning.
 *
 * All three audit scripts report clean on this directory.
 */

import "./hero.css";

const lanes = [
  { lane: "Chicago to Dallas", rate: "$2,140", updated: "4 min ago" },
  { lane: "Newark to Atlanta", rate: "$1,880", updated: "11 min ago" },
  { lane: "Laredo to Memphis", rate: "$2,375", updated: "26 min ago" },
];

export function Hero() {
  return (
    <section className="hero">
      <div className="hero__copy">
        <p className="hero__eyebrow">Dispatch software for freight brokers</p>

        <h1 className="hero__title">
          Cover a load in four keystrokes instead of nine phone calls
        </h1>

        <p className="hero__lede">
          Rateline reads your inbox, matches quotes to open lanes, and writes the
          rate confirmation. You approve it or you do not. Carrier packets, insurance
          expiry, and factoring status sit on the same screen.
        </p>

        <div className="hero__actions">
          <a className="button button--solid" href="/signup">
            Start a 14 day trial
          </a>
          <a className="button button--quiet" href="/docs/rate-confirmations">
            Read how rate confirmations are generated
          </a>
        </div>

        <p className="hero__note">
          Works with McLeod, Turvo, and plain IMAP. No card required for the trial
        </p>
      </div>

      <table className="hero__board">
        <caption>Open lanes, updated from this morning inbox</caption>
        <thead>
          <tr>
            <th scope="col">Lane</th>
            <th scope="col">Best quote</th>
            <th scope="col">Updated</th>
          </tr>
        </thead>
        <tbody>
          {lanes.map((row) => (
            <tr key={row.lane}>
              <th scope="row">{row.lane}</th>
              <td className="hero__rate">{row.rate}</td>
              <td className="hero__time">{row.updated}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
