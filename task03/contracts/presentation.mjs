// Presentation reference only. Canonical times and IRR integers remain unchanged.
export function tomanText(irr) {
  if (!Number.isSafeInteger(irr) || irr < 0) throw new RangeError("safe integer IRR required");
  const x = BigInt(irr);
  const a = x / 10n, b = x % 10n;
  // Exact conversion communicated as text; no binary fractional math.
  return a.toString() + (b === 0n ? "" : "." + b.toString());
}
export function persianDateParts(utc) {
  if (typeof utc !== "string" || !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,6})?Z$/.test(utc)) throw new TypeError("UTC Z required");
  const date = new Date(utc);
  if (!Number.isFinite(date.valueOf())) throw new RangeError("invalid instant");
  // Reject Date's silent rollover for invalid calendar values.
  if (date.toISOString().slice(0,19) !== utc.slice(0,19)) throw new RangeError("invalid calendar date");
  const fmt = new Intl.DateTimeFormat("fa-IR-u-ca-persian-nu-latn",{timeZone:"Asia/Tehran",year:"numeric",month:"2-digit",day:"2-digit"});
  if (fmt.resolvedOptions().calendar !== "persian") throw new Error("Persian calendar unavailable");
  const parts=Object.fromEntries(fmt.formatToParts(date).map(p=>[p.type,p.value]));
  return {year:parts.year,month:parts.month,day:parts.day};
}
