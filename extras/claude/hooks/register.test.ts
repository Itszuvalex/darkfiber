import type { CommandRunInput } from 'claude-code'
import { expect, test } from 'claude-code/testing'

import { look } from './register.js'
import { VARIANTS, type VariantId } from './variants.js'

test('every variant paints on Desktop in both modes', async () => {
  for (const id of Object.keys(VARIANTS) as VariantId[]) {
    const { problems } = look(id)
    const blocking = problems.filter(line => line.startsWith("Desktop won't paint"))

    expect(blocking.map(line => `${id}: ${line}`)).toEqual([])
  }
})

test('/darkfiber switches the variant and keeps it', async ($, on) => {
  const stored = new Map<string, unknown>()
  const sets: unknown[] = []

  on('command.register', (_, e) => ({ value: { command: e.name } }))
  on('store.get', (_, e) => ({ value: stored.get(e.key) }))
  on('store.set', (_, e) => {
    stored.set(e.key, e.value)
    return { value: undefined }
  })
  on('theme.set', (_, e) => {
    sets.push(e)
    return { value: { isDrawn: true as const, requestId: 'look' } }
  })
  on('session.start', (_, e) => ({ cwd: e.cwd }))

  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  expect(sets.length).toBe(1)

  const list = await $.command.run({ command: 'darkfiber', args: '' } as CommandRunInput)
  expect(list.text).toMatch(/set to frost/)

  const run = (args: string) => $.command.run({ command: 'darkfiber', args } as CommandRunInput)
  const green = await run('green')
  expect(green.text).toMatch(/green is on/)
  expect(stored.get('variant')).toBe('green')
  expect(sets.length).toBe(2)

  const bad = await run('pink')
  expect(bad.text).toMatch(/No Darkfiber variant/)
})
