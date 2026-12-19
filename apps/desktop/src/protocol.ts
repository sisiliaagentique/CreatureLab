export type Geom = {name: string, shape: 'box'|'sphere'|'capsule', size: number[]}
export type Health = {
  geoms: Geom[], os: string, arch: string, mujoco: string, model: string,
  python: string, engine: string, dt: number, stride: number, mass: number, motors: number
}
export type Frame = {
  poses: number[][], joints: number[], time: number, ticks: number, height: number,
  drive: number, contacts: number, running: boolean
}
export type Recording = {version: 1, health: Health, frames: Frame[]}
type Invoke = (name:string, args: Record<string,unknown>) => Promise<string>
declare global {
  interface Window {
    __TAURI__?: { core: { invoke: Invoke } }
    __CAPTURE__?: Recording
  }
}

export function validateFrame(frame: Frame, count: number) {
  if (!Array.isArray(frame.poses) || frame.poses.length !== count ||
      !frame.poses.every(p => p.length === 7 && p.every(Number.isFinite)) ||
      !Array.isArray(frame.joints) || frame.joints.length !== 8 ||
      !frame.joints.every(Number.isFinite) || typeof frame.running !== 'boolean' ||
      ![frame.time, frame.ticks, frame.height, frame.drive, frame.contacts].every(Number.isFinite)) {
    throw new Error('La pose reçue est invalide.')
  }
  return frame
}

let serial = 0
export async function exchange(type: string, payload: Record<string, number> = {}) {
  const request = { request_id: String(++serial), protocol_version: 1, timestamp: Date.now(), type, payload }
  if (!window.__TAURI__) throw new Error('Ouvrez CreatureLab depuis Tauri ou chargez la capture autonome.')
  const raw = await window.__TAURI__.core.invoke('exchange', {line: JSON.stringify(request)})
  const reply = JSON.parse(raw)
  if (reply.protocol_version !== 1 || reply.request_id !== request.request_id) {
    throw new Error('Réponse du moteur désynchronisée.')
  }
  if (reply.type === 'error.reported') throw new Error('Moteur · ' + reply.payload.code)
  if (reply.type !== (type === 'engine.health' ? 'engine.ready' : 'creature.pose')) {
    throw new Error('Type de message inattendu.')
  }
  return reply.payload
}

export function frameIndex(seconds: number, recording: Recording) {
  const stride = recording.frames[1].time
  return Math.min(recording.frames.length - 1, Math.max(0, Math.floor(seconds / stride + 1e-8)))
}
