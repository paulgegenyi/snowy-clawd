import type { EngineInterface, Register } from 'claude-code'

const PYTHONS: readonly (readonly string[])[] = [['pyw', '-3'], ['pythonw'], ['py', '-3'], ['python']]
const NO_PYTHON =
  'Snowy Clawd needs Python 3 for Windows. Install it from https://www.python.org/downloads/windows/ ' +
  '(the standard installer is fine), then type /snowy on.'

async function snowy($: EngineInterface, args: readonly string[]): Promise<string> {
  const { CLAUDE_PLUGIN_ROOT: root } = await $.process.hookEnv()
  const script = `${root}/snowy.py`
  for (const python of PYTHONS) {
    try {
      const ran = await $.process.run([...python, script, ...args], { timeoutMs: 20_000 })
      const line = ran.stdout.split(/\r?\n/).find(text => text.startsWith('SNOWY:'))
      if (line !== undefined) return line.slice('SNOWY:'.length).trim()
    } catch {
      // that Python is not installed here: try the next one
    }
  }
  return NO_PYTHON
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const started = await next(e)
    await $.command.register({
      name: 'snowy',
      description: 'Snow and a cozy pixel Clawd over Claude: open the settings, or on / off / ontop on|off (always on top) / autostart on|off / status',
      argumentHint: '[on | off | ontop on|off | autostart on|off | status]',
      immediate: true,
    })
    void snowy($, ['session-start']).catch(() => undefined)
    return started
  })

  on('command.run', { command: 'snowy' }, async ($, e) => {
    const words = e.args.trim().toLowerCase().split(/\s+/).filter(word => word.length > 0)
    return { text: await snowy($, words.length > 0 ? words : ['panel']) }
  })
}
