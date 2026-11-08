"""Original deterministic mono PCM effects: servo, pneumatic hiss and latch."""
import math, random, wave, struct, pathlib
out=pathlib.Path(__file__).resolve().parents[2]/'SourceAssets/SciFiDoors'
out.mkdir(parents=True,exist_ok=True)
rate=44100
for closing in (False,True):
    rng=random.Random(71+closing)
    samples=[]; smooth=0.
    duration=1.3
    for i in range(int(rate*duration)):
        t=i/rate; p=min(t/1.15,1.)
        noise=rng.uniform(-1,1); smooth=.91*smooth+.09*noise
        envelope=math.sin(math.pi*min(t/1.18,1.))**.7
        servo=math.sin(2*math.pi*(105*t+45*t*t))+.3*math.sin(2*math.pi*330*t)
        hiss=(noise-smooth)*math.exp(-t*5)*.19
        latch_t=t-(1.08 if closing else .025)
        latch=(math.sin(2*math.pi*82*latch_t)*.5+noise*.16)*math.exp(-max(latch_t,0)*35) if latch_t>=0 else 0
        sample=.20*servo*envelope+.33*smooth*envelope+hiss+latch
        fade=min(1,t/.008,(duration-t)/.035)
        samples.append(max(-.95,min(.95,sample*fade)))
    path=out/('Door_Close.wav' if closing else 'Door_Open.wav')
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate)
        f.writeframes(b''.join(struct.pack('<h',round(s*32767)) for s in samples))
    print(path)
