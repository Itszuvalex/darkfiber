import type { EngineInterface, Register } from 'claude-code'

import { makeColors } from './make-colors.js'
import { VARIANTS, type Mode, type VariantId } from './variants.js'

const DEFAULT: VariantId = 'frost'
const IDS = Object.keys(VARIANTS) as VariantId[]

const isVariant = (s: string): s is VariantId => (IDS as string[]).includes(s)

// Darkfiber's code colors land on the app's five roles: keywords -> accent,
// strings -> success, numbers -> pro. danger and warning stay red and yellow,
// so errors and warnings still read as errors and warnings.
const git = (m: Mode) => ({
  added: m.added,
  removed: m.removed,
  modified: m.modified,
  conflicting: m.conflict,
  merged: m.merged,
})

const roles = (m: Mode) => ({
  accent: m.keyword,
  danger: m.red,
  success: m.green,
  warning: m.yellow,
  pro: m.number,
})

export function look(id: VariantId) {
  const v = VARIANTS[id]
  const { dark, light } = v

  return makeColors({
    label: v.title,
    id: `darkfiber-${id}`,
    // Code blocks use the app's highlighter, picked by name; Nord's is Darkfiber's base.
    codeTheme: { dark: 'nord' },
    dark: {
      roles: roles(dark),
      git: git(dark),
      gray: {
        anchors: {
          // The editor background is the page; cards and panels step up.
          'surface-0': dark.bg,
          'surface-1': dark.black2,
          'surface-2': dark.surface,
          'text-primary': dark.fgBright,
          'text-secondary': dark.fg,
          'text-muted': dark.muted,
        },
      },
    },
    light: {
      roles: roles(light),
      git: git(light),
      gray: {
        anchors: {
          // Light pages sit darkest; Darkfiber's background is the page.
          'surface-0': light.bg,
          'text-primary': light.fgBright,
          'text-secondary': light.fg,
          'text-muted': light.muted,
        },
      },
    },
  })
}

async function apply($: EngineInterface, id: VariantId) {
  const { theme, problems } = look(id)
  const unpainted = problems.find(line => line.startsWith("Desktop won't paint"))

  if (unpainted !== undefined) {
    $.ui.toast(`Darkfiber ${id}: ${unpainted}`)
  }

  return $.theme.set({ colors: theme })
}

async function current($: EngineInterface): Promise<VariantId> {
  const saved = await $.store.get('variant')

  return typeof saved === 'string' && isVariant(saved) ? saved : DEFAULT
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'darkfiber',
      description: 'Switch the Darkfiber look (frost, red, orange, yellow, green, blue, purple)',
      argumentHint: '[variant]',
      immediate: true,
    })

    const set = await apply($, await current($))

    if (!set.isDrawn && set.reason !== undefined) {
      $.ui.status(`Darkfiber: ${set.reason}`)
    }

    return next(e)
  })

  on('command.run', { command: 'darkfiber' }, async ($, e) => {
    const want = e.args.trim().toLowerCase()
    const now = await current($)

    if (want === '') {
      const list = IDS.map(id => `${id === now ? '●' : '○'} ${id}: ${VARIANTS[id].description}`)

      return { text: `Darkfiber is set to ${now}. Run /darkfiber <variant> to switch.\n\n${list.join('\n')}` }
    }

    if (!isVariant(want)) {
      return { text: `No Darkfiber variant "${want}". Pick one of: ${IDS.join(', ')}.` }
    }

    await $.store.set('variant', want)
    const set = await apply($, want)

    return {
      text: set.isDrawn
        ? `Darkfiber ${want} is on, and stays on in later sessions.`
        : `Saved ${want}, but nothing draws it here: ${set.reason ?? 'this surface draws no themes'}.`,
    }
  })
}
