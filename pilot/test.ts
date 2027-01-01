import { receipt } from './app';

if (receipt(999, 10) !== 'Total: $8.99' || receipt(199, 50) !== 'Total: $1.00') {
  throw new Error('Downstream receipt rounding regression');
}
for (const invalid of [-1, NaN, 2.5, 101]) {
  try {
    receipt(199, invalid);
    throw new Error('Invalid discount accepted');
  } catch (error) {
    if (!(error instanceof RangeError)) throw error;
  }
}
