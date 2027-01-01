import { netCents } from './shared';

export function receipt(price: number, discount: number): string {
  if (!Number.isSafeInteger(price) || price < 0 || price > 1_000_000 ||
      !Number.isInteger(discount) || discount < 0 || discount > 100) {
    throw new RangeError('Invalid price or discount');
  }
  return `Total: $${(netCents(price, discount) / 100).toFixed(2)}`;
}
