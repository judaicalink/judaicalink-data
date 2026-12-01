export const meta = {
  name: 'rujen-translate',
  description: 'Translate the 494 rujen packages into English with Haiku (guidelines + check), one retry for packages with flags left',
  phases: [
    { title: 'Translate', detail: 'one Haiku agent per package: translate, check, fix', model: 'haiku' },
    { title: 'Retry', detail: 'second Haiku pass on packages with missing output or flags left', model: 'haiku' },
  ],
}

const RUN = '<workspace>/lokal/work/rujen-translation/run'
const ids = Array.from({ length: 494 }, (_, i) => 'p' + String(i + 1).padStart(4, '0'))
const SCHEMA = {
  type: 'object',
  properties: {
    package: { type: 'string' },
    flags_left: { type: 'integer' },
    unsure: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, why: { type: 'string' } }, required: ['name', 'why'] } },
  },
  required: ['package', 'flags_left', 'unsure'],
}

const translate = (p) => agent(
  `Read ${RUN}/agent-prompt.md and do exactly what it says, with {P} = ${p}.`,
  { label: `translate ${p}`, phase: 'Translate', model: 'haiku', schema: SCHEMA })

const retry = (prev, p) => {
  if (prev && prev.flags_left <= 1) return prev
  return agent(
    `A translation package of the Encyclopedia of Russian Jewry needs a second pass. Guidelines: <workspace>/judaicalink-data/generators/rujen-translation/guidelines.md. Input: ${RUN}/packages/${p}.txt (blocks "=== <name>" + Russian). Output: ${RUN}/out/${p}.txt (same blocks, English). ` +
    `If the output file is missing or lacks blocks, translate the missing blocks following the guidelines and write/complete the file (same names, same order). ` +
    `Then run \`python3 ${RUN}/check.py ${p}\`; for every flag compare with the Russian and fix real errors with the Edit tool (some flags are false alarms). Run the check again. Return the package id, flags left, and up to 3 articles you were unsure about.`,
    { label: `retry ${p}`, phase: 'Retry', model: 'haiku', schema: SCHEMA })
    .then(r => r ? { ...r, retried: true } : { package: p, flags_left: -1, unsure: [], failed: true })
}

const results = await pipeline(ids, (_, p) => translate(p), (prev, p) => retry(prev, p))
const failed = results.map((r, i) => r ? null : ids[i]).filter(Boolean).concat(results.filter(r => r && r.failed).map(r => r.package))
log(`done: ${results.filter(Boolean).length} packages, failed: ${failed.length}`)
return {
  failed,
  flagged: results.filter(r => r && r.flags_left > 0).map(r => ({ p: r.package, f: r.flags_left })),
  retried: results.filter(r => r && r.retried).map(r => r.package),
  unsure: results.filter(Boolean).flatMap(r => (r.unsure || []).map(u => ({ p: r.package, ...u }))),
}
