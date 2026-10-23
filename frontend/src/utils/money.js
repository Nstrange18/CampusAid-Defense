// Exact minor-unit arithmetic for API Decimal strings. Backend remains authoritative.
export function cents(value = 0) {
  if (typeof value === 'bigint') return value;
  const text = String(value ?? 0);
  const match = /^(-?)(\d+)(?:\.(\d{1,2}))?$/.exec(text);
  if (!match) throw new Error('Invalid monetary amount');
  return (match[1] ? -1n : 1n) * (BigInt(match[2]) * 100n + BigInt((match[3] || '').padEnd(2, '0')));
}

export function sumMoney(values) {
  return values.reduce((total, value) => total + cents(value), 0n);
}

export function formatMoney(value) {
  const amount = cents(value);
  const absolute = amount < 0n ? -amount : amount;
  return `${amount < 0n ? '-' : ''}${(absolute / 100n).toLocaleString('en-NG')}.${String(absolute % 100n).padStart(2, '0')}`;
}
