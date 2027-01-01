export function netCents(price: number, discount: number): number {
  return Math.round(price * (100 - discount) / 100);
}
