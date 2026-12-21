
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine
} from "recharts";

const performanceData = [
  { window: "Apr 06", f1: 0.6293, count: 497 },
  { window: "Apr 13", f1: 0.5878, count: 460 },
  { window: "Apr 20", f1: 0.6151, count: 686 },
  { window: "Apr 27", f1: 0.5481, count: 696 },
  { window: "May 04", f1: 0.5859, count: 767 },
  { window: "May 11", f1: 0.5700, count: 632 },
  { window: "May 18", f1: 0.5404, count: 498 },
  { window: "May 25", f1: 0.5461, count: 434 },
  { window: "Jun 01", f1: 0.4444, count: 392 },
  { window: "Jun 08", f1: 0.5549, count: 299 },
  { window: "Jun 15", f1: 0.5774, count: 350 },
  { window: "Jun 22", f1: 0.5891, count: 385 },
  { window: "Jun 29", f1: 0.4554, count: 318 },
  { window: "Jul 06", f1: 0.5993, count: 438 },
  { window: "Jul 13", f1: 0.5208, count: 308 },
  { window: "Jul 20", f1: 0.4340, count: 198 },
  { window: "Jul 27", f1: 0.5606, count: 230 }
];

function CustomTooltip({ active, payload }) {
  if (!active || !payload?.length) return null;

  const point = payload[0].payload;

  return (
    <div className="chart-tooltip">
      <strong>{point.window}, 2017</strong>
      <p>F1 Score: <b>{point.f1.toFixed(4)}</b></p>
      <p>Observations: <b>{point.count}</b></p>
    </div>
  );
}

export default function PerformanceChart() {
  return (
    <div className="panel performance-panel">
      <div className="panel-heading">
        <div>
          <div className="eyebrow">HISTORICAL MODEL BEHAVIOR</div>
          <h2>Performance Signal Stream</h2>
        </div>
        <span className="chart-period">7-DAY WINDOWS</span>
      </div>

      <div className="chart-legend">
        <span><i className="legend-line" /> F1 Score</span>
        <span><i className="legend-dash" /> Reference F1 · 0.6151</span>
      </div>

      <div className="performance-chart">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart
            data={performanceData}
            margin={{ top: 15, right: 20, left: 0, bottom: 5 }}
          >
            <CartesianGrid
              stroke="#26374c"
              strokeDasharray="3 5"
              vertical={false}
            />

            <XAxis
              dataKey="window"
              tick={{ fill: "#8297b0", fontSize: 10 }}
              axisLine={{ stroke: "#34465d" }}
              tickLine={false}
              interval={2}
            />

            <YAxis
              domain={[0.3, 0.7]}
              tick={{ fill: "#8297b0", fontSize: 10 }}
              axisLine={false}
              tickLine={false}
              tickFormatter={(value) => value.toFixed(2)}
              width={42}
            />

            <Tooltip content={<CustomTooltip />} />

            <ReferenceLine
              y={0.6151}
              stroke="#f3b85e"
              strokeDasharray="6 5"
              label={{
                value: "Reference",
                fill: "#f3b85e",
                fontSize: 10,
                position: "insideTopRight"
              }}
            />

            <Line
              type="monotone"
              dataKey="f1"
              stroke="#42d9f4"
              strokeWidth={2.5}
              dot={{ fill: "#42d9f4", stroke: "#0c1727", strokeWidth: 2, r: 3 }}
              activeDot={{ r: 7, fill: "#a78bfa", stroke: "#ffffff" }}
              animationDuration={1200}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="chart-footnote">
        <span>17 eligible historical windows</span>
        <span>Windows with at least 100 observations</span>
      </div>
    </div>
  );
}
