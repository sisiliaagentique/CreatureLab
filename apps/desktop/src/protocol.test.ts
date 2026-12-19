import {expect, it} from 'vitest'
import {frameIndex, validateFrame, type Frame, type Recording} from './protocol'

it('bounds playback and reaches exact sample times', () => {
  const rec = {frames: [0, .02, .04, .06].map(time => ({time}))} as Recording
  expect([-.2,.019,.04,.06,2].map(t => frameIndex(t,rec))).toEqual([0,0,2,3,3])
})

it('rejects corrupt transforms and mismatched body counts', () => {
  const f: Frame = { poses: [[0,0,1,1,0,0,0]], time:0, ticks:0, joints:Array(8).fill(0),
    running:false, height:1, drive:0, contacts:0 }
  expect(validateFrame(f,1)).toBe(f)
  expect(() => validateFrame(f,2)).toThrow()
  f.poses[0][2] = NaN
  expect(() => validateFrame(f,1)).toThrow()
})
