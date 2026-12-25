/** Fast input-size estimate for mixed English and Khmer text; not model-tokenizer exact. */
export function estimateInputTokens(text: string) {
  let estimate = 0;
  const parts = text.match(/[\p{Script=Khmer}\p{M}]+|[A-Za-z0-9]+|[^\s]/gu) ?? [];
  for (const part of parts) {
    if (/^[A-Za-z0-9]+$/u.test(part)) estimate += Math.ceil(part.length / 4);
    else if (/[\p{Script=Khmer}]/u.test(part)) estimate += Math.ceil(([...part].length / 2) * 2.5);
    else estimate += 1;
  }
  return estimate;
}
