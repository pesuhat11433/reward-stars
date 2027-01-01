"""python3 sound.py out.wav  – original synthesized beat + effects, timed to the scenes in recap.html"""
import sys, wave, numpy as np
SR, L = 44100, 21.0; n = int(SR*L); mix = np.zeros((n, 2)); rng = np.random.default_rng(7)
def add(t, x, g=1, pan=0):
    i = int(t*SR)
    if i >= n: return
    x = x[:n-i]; mix[i:i+len(x), 0] += x*g*(1-max(0, pan)); mix[i:i+len(x), 1] += x*g*(1+min(0, pan))
T = lambda d: np.arange(int(SR*d))/SR
hz = lambda m: 440*2**((m-69)/12)
def kick(): t = T(.28); return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*32))))*np.exp(-t*13)
def noise(d, lo, hi): # band-limited by FFT
    x = np.fft.rfft(rng.standard_normal(int(SR*d))); f = np.fft.rfftfreq(int(SR*d), 1/SR); x[(f < lo) | (f > hi)] = 0; x = np.fft.irfft(x, int(SR*d)); return x/np.abs(x).max()
def hat(): return noise(.05, 7000, 16000)*np.exp(-T(.05)*80)
def clap(): return noise(.16, 900, 5000)*np.exp(-T(.16)*26)
def pluck(m, d=.4): t = T(d); return (np.sin(2*np.pi*hz(m)*t)+.35*np.sin(4*np.pi*hz(m)*t)*np.exp(-t*12)+.15*np.sin(8*np.pi*hz(m)*t)*np.exp(-t*25))*np.exp(-t*9)*np.minimum(1, t*400)
def bass(m, d=.22): t = T(d); return np.tanh(2*np.sin(2*np.pi*hz(m)*t))*np.exp(-t*6)*np.minimum(1, t*200)
def whoosh(d=.34): return noise(d, 300, 5200)*np.sin(np.pi*np.linspace(0, 1, int(SR*d)))**2.5
def pop(f=500): t = T(.09); return np.sin(2*np.pi*(f*t+f*4*t*t))*np.exp(-t*35)
def click(): return noise(.03, 1500, 9000)*np.exp(-T(.03)*150)
def bell(m): t = T(.7); return (np.sin(2*np.pi*hz(m)*t)+.5*np.sin(2*np.pi*hz(m)*2.76*t)*np.exp(-t*8))*np.exp(-t*6)
B = .5; chords = [(60, 64, 67, 72), (57, 60, 64, 69), (53, 57, 60, 65), (55, 59, 62, 67)]
for b in range(42):
    t = b*B; c = chords[(b//4) % 4]; full = t >= 4.5
    if b % 2 == 0 or full: add(t, kick(), .75 if full else .45)
    if b % 2 and t > 1.9: add(t, clap(), .22)
    for s in range(4 if full else 2): add(t+s*B/(4 if full else 2), hat(), .1 if s % 2 else .06, .3)
    if t > 1.9: add(t, bass(c[0]-24), .26); add(t+.375, bass(c[0]-24+(12 if b % 4 == 3 else 0)), .2)
    for s, k in enumerate([0, 2, 3, 1]):
        if full or s % 2 == 0: add(t+s*B/4, pluck(c[k]+12), .13, (-1)**s*.35)
for t in [4.0, 4.33, 4.98, 5.58, 5.98, 6.75, 7.3, 7.8, 8.32, 17.68, 18.2, 18.7, 19.18, 19.85, 20.33]: add(t, whoosh(), .34)
for t in [15.25, 15.78, 16.33, 16.83]: add(t, whoosh(.4), .3)
for t in [8.72, 9.3, 9.9, 10.42]: add(t, click(), .7); add(t+.05, whoosh(.3), .22)
for t in [11.18, 11.62, 12.08, 12.56]: add(t, whoosh(.22), .26); add(t, pop(), .35)
for a, b, m in [(13.07, 13.48, 79), (13.72, 14.02, 72), (14.24, 14.55, 84), (14.78, 15.02, 76)]:
    add(a, click(), .8)
    for x in np.arange(a+.05, b, .045): add(x, click(), .25)
    add(b, bell(m), .28)
    if m == 84: [add(b+i*.06, bell(m+k), .16, (-1)**i*.5) for i, k in enumerate([4, 7, 12, 16])]
for i, t in enumerate([20.56, 20.61, 20.66]): add(t, pop(420+i*130), .45); add(t, bell(72+i*4), .2)
mix[-int(.25*SR):] *= np.linspace(1, 0, int(.25*SR))[:, None]
mix = np.tanh(mix*1.1); mix *= .89/np.abs(mix).max()
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes())
