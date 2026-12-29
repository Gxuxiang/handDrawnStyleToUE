// UE Custom node body for one shoe. Output Float3, in cm.
// FootXY is the last ground contact point. FacingXY points toward the toes.
float2 forwardDir = FacingXY / max(length(FacingXY), 0.0001);
if (dot(forwardDir, forwardDir) < 0.5) forwardDir = float2(1.0, 0.0);
float2 rightDir = float2(-forwardDir.y, forwardDir.x);
float2 diff = FieldXY - FootXY;
float2 localPos = float2(dot(diff, forwardDir), dot(diff, rightDir));
float r = length(localPos / float2(20.0, 12.0));
float mask = (1.0 - smoothstep(0.38, 1.0, r)) * saturate(Pressure);
float2 outward = diff / max(4.0, length(diff));
return float3(6.0 * outward + 2.0 * forwardDir, -12.0) * mask;
