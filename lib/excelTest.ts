// The local-only TEST box on profile pages: tier, Matrix and the raw Excel categories (data/excel-test.json,
// gitignored, from scripts/excel-test-data.py). The Excel's public fields reach the site through the catalog instead.
// Only `next dev` reads it. fs is loaded at runtime, not imported, so client bundles stay free of it.
export type ExcelTest = { tier: string; categories: string[]; matrix: string };

export function excelTest(name: string): ExcelTest | undefined {
  if (process.env.NODE_ENV !== 'development') return undefined;
  const fs = globalThis.process?.getBuiltinModule?.('fs') as typeof import('node:fs') | undefined;
  if (!fs) return undefined;
  try { return JSON.parse(fs.readFileSync('data/excel-test.json', 'utf8'))[name]; } // read per call so a regenerated file shows without a restart
  catch { return undefined; }
}
