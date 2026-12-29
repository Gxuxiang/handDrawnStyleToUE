// UE Custom node body. Output Float3. RG = bend vector, B = signed albedo change.
// XY in cm, t in seconds. Positive speed moves a crest along WindXY.
float2 d = WindXY / max(length(WindXY), 0.0001);
float2 lateral = float2(-d.y, d.x);
float t = ClockSec - LagSec;
float side = dot(FieldXY, lateral);
float distanceAlong = dot(FieldXY, d) + 37.0 * sin(side * 0.008);
float phase = 6.2831853 * (distanceAlong - t * SpeedCm) / max(SpacingCm, 1.0);
float crest = pow(saturate(0.5 + 0.5 * cos(phase)), 7.0);
float front = pow(saturate(0.5 + 0.5 * cos(phase - 0.76)), 6.0);
float strength = saturate(Gain) * saturate(length(WindXY));
float smallWave = 0.055 * sin(phase * 3.0 + side * 0.07 + t * 3.8);
float bend = (0.07 + 0.88 * crest + smallWave) * strength;
return float3(d * bend, (0.14 * crest - 0.115 * front) * strength);
