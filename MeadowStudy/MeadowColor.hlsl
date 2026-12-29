// UE Custom node body. Output Float3. Inputs are scalars.
// All colors below are linear RGB. This only affects albedo.
float lane = saturate(Lane);
float slope = clamp(2.6 * (NoiseHere - NoiseAhead), -0.32, 0.32);
float tone = saturate(0.18 + 0.61 * NoiseHere + slope + 0.29 * lane);
float border = 1.0 - smoothstep(0.018, 0.145, abs(tone - 0.51));
float ink = (LeafValue - 128.0 / 255.0) * 2.0;
float v = saturate(tone + ink * (0.022 + 0.19 * border));
float3 cool = float3(0.059, 0.135, 0.088);
float3 mid  = float3(0.255, 0.335, 0.103);
float3 warm = float3(0.735, 0.565, 0.174);
float3 base = lerp(cool, mid, smoothstep(0.09, 0.59, v));
return lerp(base, warm, smoothstep(0.45, 0.93, v));
