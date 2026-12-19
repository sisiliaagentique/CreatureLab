import type {Frame, Health} from './protocol'
export function createScene(el: HTMLDivElement, model: Health): {
  setFrame(f: Frame): void
  reset(): void
  grid(enabled: boolean): void
  dispose(): void
}
