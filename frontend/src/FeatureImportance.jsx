
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Cell
} from "recharts";

const features = [
  { feature: "Low confidence rate", importance: 0.3266 },
  { feature: "Average PSI", importance: 0.1700 },
  { feature: "Missing rate", importance: 0.1407 },
  { feature: "Maximum PSI", importance: 0.0955 },
  { feature: "Window number", importance: 0.0736 },
  { feature: "Model age", importance: 0.0697 },
  { feature: "F1 change", importance: 0.0524 },
  { feature: "Prediction mean", importance: 0.0351 },
  { feature: "Prediction std", importance: 0.0208 },
  { feature: "Prediction count", importance: 0.0156 }
];

const colors = [
  "#38d9f5", "#46c8ee", "#58b8f0", "#7799ed",
  "#8b8cf0", "#9d83ee", "#a78bfa", "#8d80d9",
  "#7776bb", "#626e9e"
];

function FeatureTooltip({ active, payload }) {
  if (!active || !payload?.length) return null;

  const item = payload[0].payload;

  return (
    <div className="chart-tooltip">
      <strong>{item.feature}</strong>
      <p>Importance: <b>{item.importance.toFixed(4)}</b></p>
    </div>
  );
}

export default function FeatureImportance() {
  return (
    <section className="panel importance-panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">MODEL EXPLAINABILITY</div>
          <h2>AI Decision Explorer</h2>
        </div>
        <span className="chart-period">RANDOM FOREST</span>
      </div>

      <p className="importance-description">
        Global feature importance scores from the trained degradation prediction model.
      </p>

      <div className="importance-chart">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={features}
            layout="vertical"
            margin={{ top: 5, right: 35, left: 12, bottom: 5 }}
          >
            <CartesianGrid
              stroke="#26374c"
              strokeDasharray="3 5"
              horizontal={false}
            />

            <XAxis
              type="number"
              domain={[0, 0.36]}
              tick={{ fill: "#8297b0", fontSize: 10 }}
              axisLine={false}
              tickLine={false}
            />

            <YAxis
              type="category"
              dataKey="feature"
              width={125}
              tick={{ fill: "#b7c9dd", fontSize: 10 }}
              axisLine={false}
              tickLine={false}
            />

            <Tooltip content={<FeatureTooltip />} />

            <Bar
              dataKey="importance"
              radius={[0, 5, 5, 0]}
              barSize={15}
              animationDuration={1200}
            >
              {features.map((item, index) => (
                <Cell key={item.feature} fill={colors[index]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="importance-insight">
        <div className="insight-icon">✦</div>
        <div>
          <strong>Top contributing feature: Low confidence rate</strong>
          <p>Global importance score: 0.3266. This is an association in the simulated training data, not a causal explanation.</p>
        </div>
      </div>
    </section>
  );
}
