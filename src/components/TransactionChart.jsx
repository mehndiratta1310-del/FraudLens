import { useState } from 'react'
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts'

const chartData = {
  '7D': [
    { day: 'Mon', transactions: 1200, flagged: 45 },
    { day: 'Tue', transactions: 1800, flagged: 62 },
    { day: 'Wed', transactions: 1500, flagged: 38 },
    { day: 'Thu', transactions: 2200, flagged: 91 },
    { day: 'Fri', transactions: 1900, flagged: 70 },
    { day: 'Sat', transactions: 2600, flagged: 110 },
    { day: 'Sun', transactions: 2300, flagged: 85 },
  ],
  '30D': [
    { day: 'Week 1', transactions: 6200, flagged: 210 },
    { day: 'Week 2', transactions: 7800, flagged: 285 },
    { day: 'Week 3', transactions: 6900, flagged: 240 },
    { day: 'Week 4', transactions: 9200, flagged: 360 },
  ],
  '90D': [
    { day: 'Month 1', transactions: 22000, flagged: 850 },
    { day: 'Month 2', transactions: 26500, flagged: 1020 },
    { day: 'Month 3', transactions: 31000, flagged: 1280 },
  ],
}

export default function TransactionChart() {
  const [period, setPeriod] = useState('7D')

  return (
    <div className="transaction-chart">
      <div className="chart-filters">
        {['7D', '30D', '90D'].map((option) => (
          <button
            type="button"
            key={option}
            className={period === option ? 'chart-filter active' : 'chart-filter'}
            onClick={() => setPeriod(option)}
          >
            {option}
          </button>
        ))}
      </div>

      <div className="chart-canvas">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart
            data={chartData[period]}
            margin={{ top: 15, right: 15, left: 5, bottom: 5 }}
          >
            <defs>
              <linearGradient id="transactionGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#7955E8" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#7955E8" stopOpacity={0} />
              </linearGradient>
            </defs>

            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E9E3F8" />
            <XAxis dataKey="day" axisLine={false} tickLine={false} tick={{ fill: '#89849E', fontSize: 11 }} />
            <YAxis axisLine={false} tickLine={false} tick={{ fill: '#89849E', fontSize: 11 }} width={45} />
            <Tooltip />

            <Area
              type="monotone"
              dataKey="transactions"
              name="Transactions"
              stroke="#7955E8"
              strokeWidth={3}
              fill="url(#transactionGradient)"
            />

            <Area
              type="monotone"
              dataKey="flagged"
              name="Flagged"
              stroke="#38BDF8"
              strokeWidth={2}
              fill="none"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
